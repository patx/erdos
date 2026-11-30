// SPDX-License-Identifier: MIT
#define POLKIT_AGENT_I_KNOW_API_IS_SUBJECT_TO_CHANGE
#include <polkitagent/polkitagent.h>
#include <errno.h>
#include <gio/gunixsocketaddress.h>
#include <glib-unix.h>
#include <glib/gstdio.h>
#include <stdio.h>
#include <sys/pidfd.h>
#include <unistd.h>

#define REQUEST_TYPE G_VARIANT_TYPE("(sssas)")

typedef struct {
    PolkitAgentListener parent;
    gint busy;
} TerminalAgent;

typedef PolkitAgentListenerClass TerminalAgentClass;
G_DEFINE_TYPE(TerminalAgent, terminal_agent, POLKIT_AGENT_TYPE_LISTENER)

typedef struct {
    GMainLoop *loop;
    gboolean authenticated;
} TerminalPrompt;

static void prompt_done(GObject *listener, GAsyncResult *result, gpointer data)
{
    TerminalPrompt *prompt = data;
    prompt->authenticated = polkit_agent_listener_initiate_authentication_finish(
        POLKIT_AGENT_LISTENER(listener), result, NULL);
    g_main_loop_quit(prompt->loop);
}

/* The parent closes its end when Polkit cancels the request. VTE gives
 * this helper its own TTY, so exiting also dismisses the blocked prompt. */
static gpointer watch_agent(gpointer socket)
{
    gchar unused;
    g_socket_receive(socket, &unused, 1, NULL, NULL);
    _exit(1);
}

static gchar *terminal_text(const gchar *text)
{
    GString *clean = g_string_new(NULL);
    for (const gchar *p = text; *p; p = g_utf8_next_char(p)) {
        gunichar c = g_utf8_get_char(p);
        g_string_append_unichar(clean, g_unichar_iscntrl(c) ? ' ' : c);
    }
    return g_string_free(clean, FALSE);
}

static gboolean authenticate_in_terminal(const gchar *path, GError **error)
{
    g_autoptr(GSocketAddress) address = g_unix_socket_address_new(path);
    g_autoptr(GSocketClient) client = g_socket_client_new();
    g_autoptr(GSocketConnection) connection =
        g_socket_client_connect(client, G_SOCKET_CONNECTABLE(address), NULL, error);
    if (!connection)
        return FALSE;

    g_autoptr(GDataInputStream) input = g_data_input_stream_new(
        g_io_stream_get_input_stream(G_IO_STREAM(connection)));
    g_autofree gchar *line = g_data_input_stream_read_line(input, NULL, NULL, error);
    if (!line)
        return FALSE;

    g_autoptr(GVariant) request = g_variant_parse(REQUEST_TYPE, line, NULL, NULL, error);
    if (!request)
        return FALSE;

    const gchar *action, *message, *cookie;
    g_auto(GStrv) strings = NULL;
    g_variant_get(request, "(&s&s&s^as)", &action, &message, &cookie, &strings);
    GList *identities = NULL;
    for (gsize i = 0; strings[i]; i++) {
        PolkitIdentity *identity = polkit_identity_from_string(strings[i], error);
        if (!identity) {
            g_list_free_full(identities, g_object_unref);
            return FALSE;
        }
        identities = g_list_prepend(identities, identity);
    }
    identities = g_list_reverse(identities);

    g_autoptr(GCancellable) cancellable = g_cancellable_new();
    g_autoptr(PolkitAgentListener) listener = polkit_agent_text_listener_new(cancellable, error);
    gboolean authenticated = FALSE;
    if (listener && identities) {
        GSocket *socket = g_socket_connection_get_socket(connection);
        g_thread_unref(g_thread_new("watch-agent", watch_agent, g_object_ref(socket)));
        g_autoptr(GMainLoop) loop = g_main_loop_new(NULL, FALSE);
        g_autoptr(PolkitDetails) details = polkit_details_new();
        g_autofree gchar *safe_action = terminal_text(action);
        g_autofree gchar *safe_message = terminal_text(message);
        TerminalPrompt prompt = { .loop = loop };
        polkit_agent_listener_initiate_authentication(listener, safe_action, safe_message,
            NULL, details, cookie, identities, cancellable, prompt_done, &prompt);
        g_main_loop_run(loop);
        authenticated = prompt.authenticated;
    }
    g_list_free_full(identities, g_object_unref);
    if (authenticated) {
        GOutputStream *output = g_io_stream_get_output_stream(G_IO_STREAM(connection));
        authenticated = g_output_stream_write_all(output, "1", 1, NULL, NULL, error);
    }
    return authenticated;
}

static gboolean open_prompt(const gchar *command, const gchar *request,
    GCancellable *cancellable, GError **error)
{
    g_autofree gchar *dir = g_dir_make_tmp("erdos-polkit-XXXXXX", error);
    if (!dir)
        return FALSE;

    g_autofree gchar *path = g_build_filename(dir, "prompt", NULL);
    g_autoptr(GSocketAddress) address = g_unix_socket_address_new(path);
    g_autoptr(GSocket) server = g_socket_new(G_SOCKET_FAMILY_UNIX,
        G_SOCKET_TYPE_STREAM, G_SOCKET_PROTOCOL_DEFAULT, error);
    g_autofree gchar *self = NULL;
    g_autoptr(GSubprocess) terminal = NULL;
    g_autoptr(GSocket) peer = NULL;
    gboolean authenticated = FALSE;
    if (!server || !g_socket_bind(server, address, FALSE, error) ||
        !g_socket_listen(server, error))
        goto cleanup;

    self = g_file_read_link("/proc/self/exe", error);
    if (!self)
        goto cleanup;

    terminal = g_subprocess_new(G_SUBPROCESS_FLAGS_NONE, error,
        command, "-e", self, "--prompt", path, NULL);
    if (!terminal)
        goto cleanup;

    /* A terminal may hand off its command to an existing instance. Wait
     * for the helper itself rather than relying on the launcher's exit. */
    g_socket_set_timeout(server, 15);
    peer = g_socket_accept(server, cancellable, error);
    if (peer) {
        g_autoptr(GSocketConnection) connection = g_socket_connection_factory_create_connection(peer);
        GOutputStream *output = g_io_stream_get_output_stream(G_IO_STREAM(connection));
        GInputStream *input = g_io_stream_get_input_stream(G_IO_STREAM(connection));
        gchar result;
        authenticated = g_output_stream_write_all(output, request, strlen(request),
            NULL, cancellable, error) &&
            g_input_stream_read(input, &result, 1, cancellable, error) == 1 && result == '1';
        g_socket_close(peer, NULL);
    }

cleanup:
    g_unlink(path);
    g_rmdir(dir);
    return authenticated;
}

static void run_prompt(GTask *task, gpointer source, gpointer request, GCancellable *cancellable)
{
    TerminalAgent *agent = source;
    g_autoptr(GError) error = NULL;
    gboolean authenticated = open_prompt("x-terminal-emulator", request, cancellable, &error);
    g_atomic_int_set(&agent->busy, FALSE);
    if (authenticated)
        g_task_return_boolean(task, TRUE);
    else if (error)
        g_task_return_error(task, g_steal_pointer(&error));
    else
        g_task_return_new_error(task, POLKIT_ERROR, POLKIT_ERROR_CANCELLED,
            "Authentication cancelled or failed");
}

static void begin_authentication(PolkitAgentListener *listener, const gchar *action,
    const gchar *message, const gchar *icon G_GNUC_UNUSED,
    PolkitDetails *details G_GNUC_UNUSED, const gchar *cookie,
    GList *identities, GCancellable *cancellable, GAsyncReadyCallback callback, gpointer data)
{
    TerminalAgent *agent = (TerminalAgent *)listener;
    g_autoptr(GTask) task = g_task_new(listener, cancellable, callback, data);
    if (!g_atomic_int_compare_and_exchange(&agent->busy, FALSE, TRUE)) {
        g_task_return_new_error(task, POLKIT_ERROR, POLKIT_ERROR_CANCELLED,
            "Another authentication prompt is open");
        return;
    }

    GVariantBuilder users;
    g_variant_builder_init(&users, G_VARIANT_TYPE_STRING_ARRAY);
    for (GList *item = identities; item; item = item->next) {
        g_autofree gchar *identity = polkit_identity_to_string(item->data);
        g_variant_builder_add(&users, "s", identity);
    }
    g_autoptr(GVariant) request = g_variant_ref_sink(
        g_variant_new("(sssas)", action, message, cookie, &users));
    g_autofree gchar *serialized = g_variant_print(request, FALSE);
    g_task_set_task_data(task, g_strconcat(serialized, "\n", NULL), g_free);
    g_task_run_in_thread(task, run_prompt);
}

static gboolean finish_authentication(PolkitAgentListener *listener G_GNUC_UNUSED,
    GAsyncResult *result, GError **error)
{
    return g_task_propagate_boolean(G_TASK(result), error);
}

static void terminal_agent_init(TerminalAgent *agent)
{
    agent->busy = FALSE;
}

static void terminal_agent_class_init(TerminalAgentClass *klass)
{
    klass->initiate_authentication = begin_authentication;
    klass->initiate_authentication_finish = finish_authentication;
}

static gboolean compositor_exited(gint fd G_GNUC_UNUSED,
    GIOCondition condition G_GNUC_UNUSED, gpointer data)
{
    g_main_loop_quit(data);
    return G_SOURCE_CONTINUE;
}

static gboolean run_agent(GError **error)
{
    const gchar *compositor = g_getenv("LABWC_PID");
    gint compositor_fd = -1;
    if (compositor) {
        gint64 pid;
        if (!g_ascii_string_to_signed(compositor, 10, 1, G_MAXINT, &pid, error))
            return FALSE;
        compositor_fd = pidfd_open((pid_t)pid, 0);
        if (compositor_fd < 0) {
            gint saved_errno = errno;
            g_set_error(error, G_IO_ERROR, g_io_error_from_errno(saved_errno),
                "Could not watch Labwc: %s", g_strerror(saved_errno));
            return FALSE;
        }
    }

    g_autoptr(PolkitSubject) subject = polkit_unix_session_new_for_process_sync(
        getpid(), NULL, error);
    g_autoptr(PolkitAgentListener) agent = g_object_new(terminal_agent_get_type(), NULL);
    gboolean registered = subject && polkit_agent_listener_register(agent,
        POLKIT_AGENT_REGISTER_FLAGS_NONE, subject, NULL, NULL, error);
    if (registered) {
        g_autoptr(GMainLoop) loop = g_main_loop_new(NULL, FALSE);
        guint watch = compositor_fd < 0 ? 0 :
            g_unix_fd_add(compositor_fd, G_IO_IN, compositor_exited, loop);
        g_main_loop_run(loop);
        if (watch)
            g_source_remove(watch);
    }
    if (compositor_fd >= 0)
        close(compositor_fd);
    return registered;
}

int main(int argc, char **argv)
{
    g_autoptr(GError) error = NULL;
    if (argc == 3 && g_str_equal(argv[1], "--prompt")) {
        if (authenticate_in_terminal(argv[2], &error))
            return 0;
    } else if (argc == 1) {
        if (run_agent(&error))
            return 0;
    } else {
        g_printerr("Usage: erdos-polkit-agent\n");
    }
    if (error)
        g_printerr("erdos-polkit-agent: %s\n", error->message);
    return 1;
}
