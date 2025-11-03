import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import style

style.use("seaborn-v0_8-darkgrid")  # Smooth and visually pleasant plots


class CSVViewerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📊 CSV Data Viewer & Grapher")
        self.root.geometry("900x650")

        self.df = None  # Placeholder for dataframe

        self.setup_style()
        self.create_widgets()

    def setup_style(self):
        """Setup a modern ttk theme and colors."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", padding=6, relief="flat", background="#4CAF50", foreground="white")
        style.map("TButton", background=[("active", "#45a049")])
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", font=("Segoe UI", 9))

    def create_widgets(self):
        # --- Top Frame (Buttons) ---
        top_frame = ttk.Frame(self.root)
        top_frame.pack(fill=tk.X, pady=10, padx=10)

        ttk.Button(top_frame, text="📂 Open CSV", command=self.load_csv).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="📈 Plot All Numeric", command=self.plot_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(top_frame, text="🎨 Custom Graph", command=self.plot_custom).pack(side=tk.LEFT, padx=5)

        # --- Treeview (Data Table) ---
        tree_frame = ttk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(tree_frame)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")

        # --- Status Bar ---
        self.status = ttk.Label(self.root, text="Load a CSV file to begin...", anchor="w")
        self.status.pack(fill=tk.X, pady=5, padx=10)

    # --- Load CSV ---
    def load_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not file_path:
            return

        try:
            self.df = pd.read_csv(file_path)
            self.display_data()
            self.status.config(text=f"Loaded: {file_path.split('/')[-1]} ({len(self.df)} rows, {len(self.df.columns)} cols)")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load CSV:\n{e}")

    # --- Display Data in Treeview ---
    def display_data(self):
        self.tree.delete(*self.tree.get_children())

        self.tree["columns"] = list(self.df.columns)
        self.tree["show"] = "headings"

        for col in self.df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)

        # Show only first 200 rows to keep it fast
        for _, row in self.df.head(200).iterrows():
            self.tree.insert("", "end", values=list(row))

    # --- Plot All Numeric Columns ---
    def plot_all(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please load a CSV first.")
            return

        numeric_df = self.df.select_dtypes(include=['number'])
        if numeric_df.empty:
            messagebox.showinfo("No Numeric Columns", "This CSV has no numeric columns.")
            return

        numeric_df.plot(subplots=True, figsize=(10, 8), title="Numeric Columns Overview")
        plt.tight_layout()
        plt.show()

    # --- Plot Custom Graph ---
    def plot_custom(self):
        if self.df is None:
            messagebox.showwarning("No Data", "Please load a CSV first.")
            return

        popup = tk.Toplevel(self.root)
        popup.title("🎨 Custom Graph Options")
        popup.geometry("350x300")
        popup.resizable(False, False)

        # X & Y selectors
        ttk.Label(popup, text="Select X-axis Column:").pack(pady=5)
        x_var = ttk.Combobox(popup, values=list(self.df.columns))
        x_var.pack(pady=5)

        ttk.Label(popup, text="Select Y-axis Column:").pack(pady=5)
        y_var = ttk.Combobox(popup, values=list(self.df.columns))
        y_var.pack(pady=5)

        # Graph Type
        ttk.Label(popup, text="Select Graph Type:").pack(pady=5)
        graph_type = ttk.Combobox(popup, values=["line", "bar", "scatter", "hist", "pie"])
        graph_type.current(0)
        graph_type.pack(pady=5)

        # Color palette
        ttk.Label(popup, text="Select Color Theme:").pack(pady=5)
        color_theme = ttk.Combobox(popup, values=["default", "seaborn-v0_8", "ggplot", "classic", "bmh"])
        color_theme.current(1)
        color_theme.pack(pady=5)

        # --- Plot Button ---
        def plot_selected():
            x = x_var.get()
            y = y_var.get()
            chart = graph_type.get()
            theme = color_theme.get()

            if chart != "pie" and (not x or not y):
                messagebox.showerror("Error", "Please select both X and Y columns.")
                return

            try:
                style.use(theme)

                if chart == "pie":
                    if not y:
                        messagebox.showerror("Error", "Please select a column for pie chart (Y-axis).")
                        return
                    self.df[y].value_counts().plot.pie(
                        autopct="%1.1f%%", figsize=(6, 6), startangle=90, title=f"Pie Chart of {y}"
                    )
                elif chart == "hist":
                    self.df[y].plot(kind="hist", bins=20, color="skyblue", edgecolor="black", title=f"Histogram of {y}")
                else:
                    self.df.plot(x=x, y=y, kind=chart, figsize=(8, 6), title=f"{y} vs {x}")

                plt.tight_layout()
                plt.show()
            except Exception as e:
                messagebox.showerror("Plot Error", str(e))

        ttk.Button(popup, text="Plot Graph", command=plot_selected).pack(pady=10)

        ttk.Label(popup, text="Tip: Try different chart types for better visualization!", foreground="gray").pack(pady=5)


# --- Run App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = CSVViewerApp(root)
    root.mainloop()

