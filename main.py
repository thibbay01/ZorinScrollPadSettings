import sys
import os
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Gdk, Adw

def save_config(valeur):
    config_path = "/etc/libinput.conf"
    line_to_write = f"scroll-factor={valeur:.1f}\n"
    
    try:
        lines = []
        if os.path.exists(config_path):
            with open(config_path, "r") as f:
                lines = f.readlines()
        
        found = False
        with open(config_path, "w") as f:
            for line in lines:
                if line.startswith("scroll-factor="):
                    f.write(line_to_write)
                    found = True
                else:
                    f.write(line)
            if not found:
                f.write(line_to_write)
        return True
    except PermissionError:
        return False

def on_save_clicked(button, slider, window):
    valeur = slider.get_value()
    success = save_config(valeur)
    
    msg = Gtk.MessageDialog(transient_for=window, modal=True)
    if success:
        msg.set_markup("<b>Configuration enregistrée !</b>\n\nLes modifications prendront effet après le redémarrage de l'appareil.")
        msg.add_button("OK", Gtk.ResponseType.OK)
    else:
        msg.set_markup("<span color='red'><b>Erreur de permissions</b></span>\n\nLance l'app avec 'sudo python3 main.py' pour enregistrer.")
        msg.add_button("Zut", Gtk.ResponseType.CLOSE)
    
    msg.connect("response", lambda d, r: d.destroy())
    msg.show()

def show_about(button, window):
    about = Gtk.AboutDialog(transient_for=window, modal=True)
    about.set_program_name("Zorin Scroll Pad Settings")  # Le nom humain
    about.set_version("1.0.0")
    about.set_authors(["Thibault (Concepteur)", "Gemini (IA Co-développeur)"])
    about.set_comments("Une interface humaine pour un réglage système.")
    about.show()

def on_activate(app):
    css_provider = Gtk.CssProvider()
    css_provider.load_from_data("""
        .square-button { 
            border-radius: 5px; 
            min-width: 32px; 
            min-height: 32px;
            font-weight: bold;
            font-family: serif;
        }
    """.encode())
    Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), css_provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    window = Gtk.ApplicationWindow(application=app)
    window.set_title("Configuration du Scroll")
    window.set_default_size(480, 300)

    main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    main_box.set_margin_top(15)
    main_box.set_margin_bottom(25)
    main_box.set_margin_start(30)
    main_box.set_margin_end(30)

    top_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
    about_button = Gtk.Button(label="i")
    about_button.add_css_class("square-button")
    
    top_bar.append(Gtk.Label(hexpand=True))
    top_bar.append(about_button)
    main_box.append(top_bar)

    label = Gtk.Label(label="Ajuste la sensibilité du pavé tactile :")
    label.set_margin_bottom(15)
    main_box.append(label)

    slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0.1, 1.0, 0.1)
    slider.set_value(0.3)
    slider.set_digits(1)
    for i in range(1, 11):
        v = i / 10.0
        slider.add_mark(v, Gtk.PositionType.BOTTOM, f"{v:.1f}")
    main_box.append(slider)

    save_button = Gtk.Button(label="Enregistrer les modifications")
    save_button.set_margin_top(30)
    save_button.add_css_class("suggested-action")
    save_button.connect("clicked", on_save_clicked, slider, window)
    main_box.append(save_button)

    about_button.connect("clicked", show_about, window)

    window.set_child(main_box)
    window.present()

# --- C'est ici qu'on a mis ton nom de projet officiel ---
app = Adw.Application(application_id="com.github.thibault.ZorinScrollPadSettings")
app.connect('activate', on_activate)
sys.exit(app.run(sys.argv))
