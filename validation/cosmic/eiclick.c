/* SPDX-License-Identifier: GPL-3.0-or-later
 * eiclick STEP...   with STEP one of  move:X,Y  click  scroll:NOTCHES (positive: down)  wait:SECONDS
 * Test helper for a nested cosmic-comp on a PRIVATE session bus only: takes the bus name cosmic-comp allows
 * for its on-screen keyboard (com.system76.CosmicOSK), asks it for an EI sender socket
 * (com.system76.CosmicComp.Ei.GetSenderSocket) and plays the steps with a virtual absolute pointer and its
 * left button and wheel, so cosmic-settings can be driven by real input events instead of written config.
 * Based on Mesmerize's eipointer.c (move only). Refuses unless MZ_PRIVATE_BUS=1 is set.
 * Build: gcc -O2 -o eiclick eiclick.c $(pkg-config --cflags --libs libei-1.0 libsystemd)
 */
#include <libei.h>
#include <linux/input-event-codes.h>
#include <systemd/sd-bus.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

static double now_s(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }

static void pump(struct ei *ei, double seconds) {
    double end = now_s() + seconds;
    while (now_s() < end) {
        struct pollfd p = { .fd = ei_get_fd(ei), .events = POLLIN };
        poll(&p, 1, 20);
        ei_dispatch(ei);
        struct ei_event *ev;
        while ((ev = ei_get_event(ei))) {
            if (ei_event_get_type(ev) == EI_EVENT_DISCONNECT) { fprintf(stderr, "EI disconnected\n"); exit(1); }
            ei_event_unref(ev);
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: eiclick move:X,Y|click|wait:S ...\n"); return 2; }
    if (!getenv("DBUS_SESSION_BUS_ADDRESS") || !getenv("MZ_PRIVATE_BUS")) {
        fprintf(stderr, "refusing: set MZ_PRIVATE_BUS=1 on a private bus\n"); return 2;
    }
    sd_bus *bus = NULL; sd_bus_error err = SD_BUS_ERROR_NULL; sd_bus_message *reply = NULL;
    int r = sd_bus_open_user(&bus);
    if (r < 0) { fprintf(stderr, "bus: %s\n", strerror(-r)); return 1; }
    if ((r = sd_bus_request_name(bus, "com.system76.CosmicOSK", 0)) < 0) { fprintf(stderr, "request_name: %s\n", strerror(-r)); return 1; }
    r = sd_bus_call_method(bus, "com.system76.CosmicComp", "/com/system76/CosmicComp/Ei",
                           "com.system76.CosmicComp.Ei", "GetSenderSocket", &err, &reply, "u", 2u);
    if (r < 0) { fprintf(stderr, "GetSenderSocket: %s\n", err.message ? err.message : strerror(-r)); return 1; }
    int fd; sd_bus_message_read(reply, "h", &fd); fd = dup(fd); sd_bus_message_unref(reply);
    struct ei *ei = ei_new_sender(NULL);
    ei_configure_name(ei, "mineral-glass-theme-test");
    if ((r = ei_setup_backend_fd(ei, fd)) < 0) { fprintf(stderr, "ei setup: %s\n", strerror(-r)); return 1; }
    struct ei_device *abs = NULL, *btn = NULL, *whl = NULL;
    double deadline = now_s() + 10;
    while (!(abs && btn && whl)) {
        if (now_s() > deadline) { fprintf(stderr, "no pointer device (absolute %d, button %d, scroll %d)\n", !!abs, !!btn, !!whl); return 1; }
        struct pollfd p = { .fd = ei_get_fd(ei), .events = POLLIN };
        poll(&p, 1, 100);
        ei_dispatch(ei);
        struct ei_event *ev;
        while ((ev = ei_get_event(ei))) {
            switch (ei_event_get_type(ev)) {
            case EI_EVENT_SEAT_ADDED:
                ei_seat_bind_capabilities(ei_event_get_seat(ev), EI_DEVICE_CAP_POINTER_ABSOLUTE, EI_DEVICE_CAP_BUTTON, EI_DEVICE_CAP_SCROLL, NULL);
                break;
            case EI_EVENT_DEVICE_RESUMED: {
                struct ei_device *d = ei_event_get_device(ev);
                if (!abs && ei_device_has_capability(d, EI_DEVICE_CAP_POINTER_ABSOLUTE)) abs = ei_device_ref(d);
                if (!btn && ei_device_has_capability(d, EI_DEVICE_CAP_BUTTON)) btn = ei_device_ref(d);
                if (!whl && ei_device_has_capability(d, EI_DEVICE_CAP_SCROLL)) whl = ei_device_ref(d);
                break;
            }
            case EI_EVENT_DISCONNECT: fprintf(stderr, "EI disconnected\n"); return 1;
            default: break;
            }
            ei_event_unref(ev);
        }
    }
    uint32_t seq = 1;
    for (int i = 1; i < argc; i++) {
        double x, y, s;
        if (sscanf(argv[i], "move:%lf,%lf", &x, &y) == 2) {
            ei_device_start_emulating(abs, seq++);
            ei_device_pointer_motion_absolute(abs, x, y);
            ei_device_frame(abs, ei_now(ei));
            ei_device_stop_emulating(abs);
            printf("moved to %.0f,%.0f\n", x, y);
        } else if (!strcmp(argv[i], "click")) {
            ei_device_start_emulating(btn, seq++);
            ei_device_button_button(btn, BTN_LEFT, true);
            ei_device_frame(btn, ei_now(ei));
            pump(ei, 0.08);
            ei_device_button_button(btn, BTN_LEFT, false);
            ei_device_frame(btn, ei_now(ei));
            ei_device_stop_emulating(btn);
            printf("clicked\n");
        } else if (sscanf(argv[i], "scroll:%lf", &s) == 1) {
            for (int n = 0; n < (int)(s < 0 ? -s : s); n++) {
                ei_device_start_emulating(whl, seq++);
                ei_device_scroll_discrete(whl, 0, s < 0 ? -120 : 120);
                ei_device_frame(whl, ei_now(ei));
                ei_device_stop_emulating(whl);
                pump(ei, 0.05);
            }
            printf("scrolled %.0f\n", s);
        } else if (sscanf(argv[i], "wait:%lf", &s) == 1) {
            pump(ei, s);
            continue;
        } else {
            fprintf(stderr, "unknown step %s\n", argv[i]); return 2;
        }
        fflush(stdout);
        pump(ei, 0.15);
    }
    pump(ei, 0.3);
    ei_device_unref(abs); ei_device_unref(btn); ei_device_unref(whl);
    ei_unref(ei); sd_bus_unref(bus);
    return 0;
}
