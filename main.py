import customtkinter as ctk
from tkinter import filedialog, messagebox
import json

class TrollAppsEditor(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.entries = {}  # store your entries after initializing the Tk base class
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")
        self.title("TrollApps JSON Editor")
        self.geometry("900x700")
        self.json_data = {
            "name": "",
            "subtitle": "",
            "description": "",
            "iconURL": "",
            "headerURL": "",
            "website": "",
            "tintColor": "#F54F32",
            "featuredApps": [],
            "apps": [],
            "news": []
        }
        self.create_widgets()


    def create_widgets(self):
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

        general_tab = self.tabview.add("General")
        self.add_entry(general_tab, "Source Name", "name")
        self.add_entry(general_tab, "Subtitle", "subtitle")
        self.add_entry(general_tab, "Description", "description")
        self.add_entry(general_tab, "Icon URL", "iconURL")
        self.add_entry(general_tab, "Header URL", "headerURL")
        self.add_entry(general_tab, "Website", "website")

        apps_tab = self.tabview.add("Apps")
        self.apps_listbox = ctk.CTkTextbox(apps_tab, height=150)
        self.apps_listbox.pack(fill="x", pady=5)

        btn_frame = ctk.CTkFrame(apps_tab)
        btn_frame.pack(fill="x", pady=5)
        ctk.CTkButton(btn_frame, text="Add App", command=self.add_app).pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="Edit App", command=self.edit_app).pack(side="left", padx=2)
        ctk.CTkButton(btn_frame, text="Remove App", command=self.remove_app).pack(side="left", padx=2)

        bottom_frame = ctk.CTkFrame(self)
        bottom_frame.pack(fill="x", pady=5)
        ctk.CTkButton(bottom_frame, text="Load JSON", command=self.load_json).pack(side="left", padx=5)
        ctk.CTkButton(bottom_frame, text="Save JSON", command=self.save_json).pack(side="right", padx=5)

    def add_entry(self, parent, label, key):
        frame = ctk.CTkFrame(parent)
        frame.pack(fill="x", pady=3)
        ctk.CTkLabel(frame, text=label, width=120).pack(side="left")
        entry = ctk.CTkEntry(frame)
        entry.pack(side="left", fill="x", expand=True)
        entry.bind("<KeyRelease>", lambda e, k=key, ent=entry: self.update_json(k, ent.get()))
        self.entries[key] = entry  # store entry for later

    def update_json(self, key, value):
        self.json_data[key] = value

    def add_app(self):
        self.edit_app_window()

    def edit_app(self):
        selection = self.apps_listbox.get("1.0", "end-1c").splitlines()
        if not selection:
            messagebox.showwarning("No selection", "Select an app index to edit.")
            return
        # simple: just pick first line to edit
        index = 0
        self.edit_app_window(index)

    def remove_app(self):
        if self.json_data["apps"]:
            self.json_data["apps"].pop()
            self.refresh_apps()

    def edit_app_window(self, index=None):
        window = ctk.CTkToplevel(self)
        window.title("Edit App")
        window.geometry("500x600")

        app_data = {
            "name": "",
            "bundleIdentifier": "",
            "developerName": "",
            "subtitle": "",
            "localizedDescription": "",
            "iconURL": "",
            "tintColor": "#F54F32",
            "screenshotURLs": [],
            "versions": [],
            "appPermissions": {}
        }
        if index is not None:
            app_data.update(self.json_data["apps"][index])

        entries = {}
        for key in ["name", "bundleIdentifier", "developerName", "subtitle", "localizedDescription", "iconURL"]:
            frame = ctk.CTkFrame(window)
            frame.pack(fill="x", pady=2)
            ctk.CTkLabel(frame, text=key, width=120).pack(side="left")
            entry = ctk.CTkEntry(frame)
            entry.insert(0, app_data[key])
            entry.pack(side="left", fill="x", expand=True)
            entries[key] = entry

        ctk.CTkButton(window, text="Edit Screenshots", command=lambda: self.edit_list_window(app_data, "screenshotURLs")).pack(pady=5)
        ctk.CTkButton(window, text="Edit Versions", command=lambda: self.edit_versions_window(app_data)).pack(pady=5)

        def save_app():
            for k, ent in entries.items():
                app_data[k] = ent.get()
            if index is not None:
                self.json_data["apps"][index] = app_data
            else:
                self.json_data["apps"].append(app_data)
            self.refresh_apps()
            window.destroy()

        ctk.CTkButton(window, text="Save", command=save_app).pack(pady=10)

    def edit_list_window(self, app_data, key):
        win = ctk.CTkToplevel(self)
        win.title(f"Edit {key}")
        win.geometry("400x300")

        listbox = ctk.CTkTextbox(win)
        listbox.pack(fill="both", expand=True, pady=5)
        for item in app_data[key]:
            listbox.insert("end", item + "\n")

        def save_list():
            items = listbox.get("1.0", "end-1c").splitlines()
            app_data[key] = items
            win.destroy()

        ctk.CTkButton(win, text="Save", command=save_list).pack(pady=5)

    def edit_versions_window(self, app_data):
        win = ctk.CTkToplevel(self)
        win.title("Edit Versions")
        win.geometry("500x400")

        textbox = ctk.CTkTextbox(win)
        textbox.pack(fill="both", expand=True, pady=5)
        for v in app_data["versions"]:
            textbox.insert("end", json.dumps(v, indent=2) + "\n\n")

        def save_versions():
            try:
                raw = textbox.get("1.0", "end-1c").strip().split("\n\n")
                app_data["versions"] = [json.loads(v) for v in raw if v.strip()]
                win.destroy()
            except json.JSONDecodeError:
                messagebox.showerror("Error", "Invalid JSON format in versions")

        ctk.CTkButton(win, text="Save", command=save_versions).pack(pady=5)

    def load_json(self):
        file_path = filedialog.askopenfilename(filetypes=[("JSON Files", "*.json")])
        if file_path:
            try:
                with open(file_path, "r") as f:
                    self.json_data = json.load(f)
                
                # Update GUI entries
                for key, entry in self.entries.items():
                    entry.delete(0, "end")
                    entry.insert(0, self.json_data.get(key, ""))
                
                self.refresh_apps()
                messagebox.showinfo("Loaded", "JSON loaded successfully!")
            except json.JSONDecodeError as e:
                messagebox.showerror("Invalid JSON", f"Failed to load file:\n{e}")



    def save_json(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON Files", "*.json")])
        if file_path:
            with open(file_path, "w") as f:
                json.dump(self.json_data, f, indent=4)
            messagebox.showinfo("Saved", "JSON saved successfully!")

if __name__ == "__main__":
    app = TrollAppsEditor()
    app.mainloop()
