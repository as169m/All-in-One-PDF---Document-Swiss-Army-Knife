# ==============================================================================
# FILE 1: Save this part as "pdf_toolkit_gui.py"
# ==============================================================================
import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# 1. Auto-install pypdf and Pillow if not present in the current Python environment
try:
    from pypdf import PdfReader, PdfWriter
    from PIL import Image, ImageOps
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-U", "pypdf", "Pillow"])
    from pypdf import PdfReader, PdfWriter
    from PIL import Image, ImageOps


class PDFSwissArmyKnifeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("All-in-One PDF Swiss Army Knife")
        self.root.geometry("660x560")
        self.root.resizable(False, False)
        self.root.configure(bg="#f8f9fa")

        self.merge_files = []
        self.img_files = []
        self.split_pdf_path = tk.StringVar()
        self.security_pdf_path = tk.StringVar()
        self.last_output_dir = os.path.join(os.path.expanduser("~"), "Downloads", "PDF_Toolkit_Output")
        os.makedirs(self.last_output_dir, exist_ok=True)

        self.build_ui()

    def build_ui(self):
        style = ttk.Style()
        if "vista" in style.theme_names():
            style.theme_use("vista")

        main_frame = tk.Frame(self.root, bg="#f8f9fa", padx=18, pady=14)
        main_frame.pack(fill="both", expand=True)

        # Header Row
        header_frame = tk.Frame(main_frame, bg="#f8f9fa")
        header_frame.pack(fill="x", pady=(0, 10))

        tk.Label(
            header_frame,
            text="All-in-One PDF Utility Suite",
            font=("Segoe UI", 15, "bold"),
            bg="#f8f9fa",
            fg="#1a1a1a",
        ).pack(side="left")

        tk.Button(
            header_frame,
            text="Open Output Folder",
            font=("Segoe UI", 9, "bold"),
            bg="#e9ecef",
            fg="#212529",
            relief="flat",
            cursor="hand2",
            command=self.open_output_folder,
            padx=12,
            pady=4,
        ).pack(side="right")

        # Notebook (Tabs)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill="both", expand=True, pady=(0, 10))

        self.tab_merge = tk.Frame(self.notebook, bg="#ffffff", padx=16, pady=14)
        self.tab_split = tk.Frame(self.notebook, bg="#ffffff", padx=16, pady=14)
        self.tab_security = tk.Frame(self.notebook, bg="#ffffff", padx=16, pady=14)
        self.tab_img2pdf = tk.Frame(self.notebook, bg="#ffffff", padx=16, pady=14)

        self.notebook.add(self.tab_merge, text="  1. Merge PDFs  ")
        self.notebook.add(self.tab_split, text="  2. Split / Extract  ")
        self.notebook.add(self.tab_security, text="  3. Password Lock / Unlock  ")
        self.notebook.add(self.tab_img2pdf, text="  4. Images to PDF  ")

        self.build_merge_tab()
        self.build_split_tab()
        self.build_security_tab()
        self.build_img2pdf_tab()

        # Global Status Bar
        self.status_label = tk.Label(
            main_frame,
            text=f"Ready. Output files save to: {self.last_output_dir}",
            font=("Segoe UI", 9),
            bg="#f8f9fa",
            fg="#555555",
            anchor="w",
        )
        self.status_label.pack(fill="x")

    # ==========================================================================
    # TAB 1: MERGE PDFs
    # ==========================================================================
    def build_merge_tab(self):
        tk.Label(
            self.tab_merge,
            text="Combine Multiple PDFs into One Document",
            font=("Segoe UI", 11, "bold"),
            bg="#ffffff",
            fg="#222222",
        ).pack(anchor="w", pady=(0, 8))

        btn_row = tk.Frame(self.tab_merge, bg="#ffffff")
        btn_row.pack(fill="x", pady=(0, 8))

        ttk.Button(btn_row, text="Add PDF Files...", command=self.add_merge_pdfs).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Move Up ↑", command=lambda: self.move_item(self.merge_listbox, self.merge_files, -1)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Move Down ↓", command=lambda: self.move_item(self.merge_listbox, self.merge_files, 1)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Remove Selected", command=lambda: self.remove_item(self.merge_listbox, self.merge_files)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Clear All", command=lambda: self.clear_list(self.merge_listbox, self.merge_files)).pack(side="right")

        list_frame = tk.Frame(self.tab_merge, bg="#ffffff")
        list_frame.pack(fill="both", expand=True, pady=(0, 12))

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.merge_listbox = tk.Listbox(
            list_frame,
            font=("Segoe UI", 9),
            selectmode=tk.SINGLE,
            yscrollcommand=scrollbar.set,
            activestyle="none",
            bd=1,
            relief="solid",
        )
        self.merge_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.merge_listbox.yview)

        tk.Button(
            self.tab_merge,
            text="Merge Selected PDFs Now",
            font=("Segoe UI", 10, "bold"),
            bg="#0d6efd",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.run_merge_pdfs,
            pady=8,
        ).pack(fill="x")

    def add_merge_pdfs(self):
        files = filedialog.askopenfilenames(title="Select PDF Files to Merge", filetypes=[("PDF Files", "*.pdf")])
        for f in files:
            self.merge_files.append(f)
            self.merge_listbox.insert(tk.END, os.path.basename(f))
        self.set_status(f"Added {len(files)} PDF(s) to merge list.", "#0d6efd")

    def run_merge_pdfs(self):
        if len(self.merge_files) < 2:
            messagebox.showwarning("Need More Files", "Please add at least 2 PDF files to merge.")
            return

        save_path = filedialog.asksaveasfilename(
            initialdir=self.last_output_dir,
            initialfile="Merged_Document.pdf",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
        )
        if not save_path:
            return

        try:
            writer = PdfWriter()
            total_pages = 0
            for pdf_path in self.merge_files:
                reader = PdfReader(pdf_path)
                for page in reader.pages:
                    writer.add_page(page)
                    total_pages += 1

            with open(save_path, "wb") as out_f:
                writer.write(out_f)

            self.last_output_dir = os.path.dirname(save_path)
            self.set_status(f"Merged {len(self.merge_files)} PDFs ({total_pages} pages) successfully!", "#198754")
            messagebox.showinfo("Merge Complete", f"Merged {total_pages} total pages into:\n{save_path}")
        except Exception as e:
            self.set_status("Error merging PDFs.", "#dc3545")
            messagebox.showerror("Merge Error", str(e))

    # ==========================================================================
    # TAB 2: SPLIT / EXTRACT PAGES
    # ==========================================================================
    def build_split_tab(self):
        tk.Label(
            self.tab_split,
            text="Extract Specific Pages or Split PDF into Single Pages",
            font=("Segoe UI", 11, "bold"),
            bg="#ffffff",
            fg="#222222",
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(self.tab_split, text="Select Source PDF:", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w")

        file_row = tk.Frame(self.tab_split, bg="#ffffff")
        file_row.pack(fill="x", pady=(4, 6))

        ttk.Entry(file_row, textvariable=self.split_pdf_path, font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True, ipady=3)
        ttk.Button(file_row, text="Browse PDF...", command=self.pick_split_pdf).pack(side="left", padx=(8, 0))

        self.split_info_label = tk.Label(
            self.tab_split,
            text="No PDF selected.",
            font=("Segoe UI", 9),
            bg="#ffffff",
            fg="#0d6efd",
            anchor="w",
        )
        self.split_info_label.pack(fill="x", pady=(0, 14))

        mode_group = tk.LabelFrame(
            self.tab_split,
            text=" Split / Extraction Mode ",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
            padx=12,
            pady=10,
        )
        mode_group.pack(fill="x", pady=(0, 18))

        self.split_mode_var = tk.StringVar(value="range")
        ttk.Radiobutton(
            mode_group,
            text="Extract Custom Page Ranges into a Single PDF (e.g., 1-3, 5, 8-10):",
            value="range",
            variable=self.split_mode_var,
        ).pack(anchor="w", pady=(0, 6))

        self.page_range_var = tk.StringVar(value="1")
        ttk.Entry(mode_group, textvariable=self.page_range_var, font=("Consolas", 10), width=35).pack(anchor="w", padx=22, pady=(0, 10))

        ttk.Radiobutton(
            mode_group,
            text="Burst / Split Every Page into Separate Individual PDF Files",
            value="all",
            variable=self.split_mode_var,
        ).pack(anchor="w")

        tk.Button(
            self.tab_split,
            text="Extract / Split PDF Now",
            font=("Segoe UI", 10, "bold"),
            bg="#0d6efd",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.run_split_pdf,
            pady=8,
        ).pack(fill="x", side="bottom")

    def pick_split_pdf(self):
        path = filedialog.askopenfilename(title="Select PDF to Split", filetypes=[("PDF Files", "*.pdf")])
        if path:
            self.split_pdf_path.set(path)
            try:
                reader = PdfReader(path)
                count = len(reader.pages)
                self.split_info_label.config(text=f"Loaded: {os.path.basename(path)}  |  Total Pages: {count}")
                self.page_range_var.set(f"1-{count}")
            except Exception as e:
                self.split_info_label.config(text=f"Could not read page count: {e}", fg="#dc3545")

    @staticmethod
    def parse_page_ranges(range_str, max_pages):
        """Parses a string like '1-3, 5, 7-9' into 0-based page indices."""
        pages = []
        for part in range_str.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                start_s, end_s = part.split("-", 1)
                start, end = int(start_s.strip()), int(end_s.strip())
                for p in range(start, end + 1):
                    if 1 <= p <= max_pages and (p - 1) not in pages:
                        pages.append(p - 1)
            else:
                p = int(part)
                if 1 <= p <= max_pages and (p - 1) not in pages:
                    pages.append(p - 1)
        return pages

    def run_split_pdf(self):
        path = self.split_pdf_path.get().strip()
        if not path or not os.path.exists(path):
            messagebox.showwarning("No PDF", "Please select a valid PDF file first.")
            return

        try:
            reader = PdfReader(path)
            total_pages = len(reader.pages)
            base_name = os.path.splitext(os.path.basename(path))[0]

            if self.split_mode_var.get() == "range":
                indices = self.parse_page_ranges(self.page_range_var.get(), total_pages)
                if not indices:
                    messagebox.showwarning("Invalid Range", f"Please enter valid page numbers between 1 and {total_pages}.")
                    return

                out_path = os.path.join(self.last_output_dir, f"{base_name}_Extracted.pdf")
                writer = PdfWriter()
                for idx in indices:
                    writer.add_page(reader.pages[idx])

                with open(out_path, "wb") as f:
                    writer.write(f)

                self.set_status(f"Extracted {len(indices)} page(s) to {os.path.basename(out_path)}", "#198754")
                messagebox.showinfo("Extraction Complete", f"Extracted {len(indices)} page(s) into:\n{out_path}")

            else:
                burst_dir = os.path.join(self.last_output_dir, f"{base_name}_Split_Pages")
                os.makedirs(burst_dir, exist_ok=True)
                for idx, page in enumerate(reader.pages, start=1):
                    writer = PdfWriter()
                    writer.add_page(page)
                    page_out = os.path.join(burst_dir, f"{base_name}_Page_{idx:03d}.pdf")
                    with open(page_out, "wb") as f:
                        writer.write(f)

                self.last_output_dir = burst_dir
                self.set_status(f"Split into {total_pages} individual PDF files!", "#198754")
                messagebox.showinfo("Split Complete", f"Saved {total_pages} individual pages inside:\n{burst_dir}")

        except Exception as e:
            self.set_status("Error splitting PDF.", "#dc3545")
            messagebox.showerror("Split Error", str(e))

    # ==========================================================================
    # TAB 3: PASSWORD LOCK / UNLOCK (TWO-WAY SECURITY)
    # ==========================================================================
    def build_security_tab(self):
        tk.Label(
            self.tab_security,
            text="Unlock Protected PDFs or Encrypt Documents with a New Password",
            font=("Segoe UI", 11, "bold"),
            bg="#ffffff",
            fg="#222222",
        ).pack(anchor="w", pady=(0, 10))

        # 1. Mode Selection Group
        sec_mode_group = tk.LabelFrame(
            self.tab_security,
            text=" 1. Choose Security Action ",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
            padx=12,
            pady=8,
        )
        sec_mode_group.pack(fill="x", pady=(0, 14))

        self.security_mode_var = tk.StringVar(value="unlock")

        ttk.Radiobutton(
            sec_mode_group,
            text="Remove Password (Unlock a protected bank statement, invoice, or Aadhaar PDF)",
            value="unlock",
            variable=self.security_mode_var,
            command=self.on_security_mode_change,
        ).pack(anchor="w", pady=2)

        ttk.Radiobutton(
            sec_mode_group,
            text="Add Password (Lock / Encrypt an unprotected PDF with AES-256 protection)",
            value="encrypt",
            variable=self.security_mode_var,
            command=self.on_security_mode_change,
        ).pack(anchor="w", pady=2)

        # 2. File Selection
        tk.Label(self.tab_security, text="2. Select Target PDF File:", font=("Segoe UI", 9, "bold"), bg="#ffffff").pack(anchor="w")

        file_row = tk.Frame(self.tab_security, bg="#ffffff")
        file_row.pack(fill="x", pady=(4, 6))

        ttk.Entry(file_row, textvariable=self.security_pdf_path, font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True, ipady=3)
        ttk.Button(file_row, text="Browse PDF...", command=self.pick_security_pdf).pack(side="left", padx=(8, 0))

        self.security_file_info = tk.Label(
            self.tab_security,
            text="No file selected.",
            font=("Segoe UI", 9),
            bg="#ffffff",
            fg="#666666",
            anchor="w",
        )
        self.security_file_info.pack(fill="x", pady=(0, 12))

        # 3. Password Input
        self.pwd_prompt_label = tk.Label(
            self.tab_security,
            text="3. Enter Current PDF Password to Unlock:",
            font=("Segoe UI", 9, "bold"),
            bg="#ffffff",
        )
        self.pwd_prompt_label.pack(anchor="w")

        pass_row = tk.Frame(self.tab_security, bg="#ffffff")
        pass_row.pack(fill="x", pady=(4, 14))

        self.pdf_password_var = tk.StringVar()
        self.pass_entry = ttk.Entry(pass_row, textvariable=self.pdf_password_var, font=("Consolas", 10), show="*")
        self.pass_entry.pack(side="left", fill="x", expand=True, ipady=3)

        self.show_pass_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            pass_row,
            text="Show Password",
            variable=self.show_pass_var,
            command=lambda: self.pass_entry.config(show="" if self.show_pass_var.get() else "*"),
        ).pack(side="left", padx=(10, 0))

        self.security_action_btn = tk.Button(
            self.tab_security,
            text="Unlock & Save Password-Free PDF",
            font=("Segoe UI", 10, "bold"),
            bg="#198754",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.run_security_action,
            pady=8,
        )
        self.security_action_btn.pack(fill="x", side="bottom")

    def on_security_mode_change(self):
        mode = self.security_mode_var.get()
        if mode == "unlock":
            self.pwd_prompt_label.config(text="3. Enter Current PDF Password to Unlock:")
            self.security_action_btn.config(
                text="Unlock & Save Password-Free PDF",
                bg="#198754",
            )
        else:
            self.pwd_prompt_label.config(text="3. Enter New Password to Encrypt PDF:")
            self.security_action_btn.config(
                text="Encrypt & Save Password-Protected PDF",
                bg="#0d6efd",
            )

    def pick_security_pdf(self):
        path = filedialog.askopenfilename(title="Select PDF File", filetypes=[("PDF Files", "*.pdf")])
        if path:
            self.security_pdf_path.set(path)
            try:
                reader = PdfReader(path)
                state = "Encrypted (Locked)" if reader.is_encrypted else "Unprotected (Unlocked)"
                color = "#d9534f" if reader.is_encrypted else "#198754"
                self.security_file_info.config(
                    text=f"File: {os.path.basename(path)}  |  Current Status: {state}",
                    fg=color,
                )
            except Exception:
                self.security_file_info.config(text=f"Selected: {os.path.basename(path)}", fg="#0d6efd")

    def run_security_action(self):
        path = self.security_pdf_path.get().strip()
        pwd = self.pdf_password_var.get()
        mode = self.security_mode_var.get()

        if not path or not os.path.exists(path):
            messagebox.showwarning("Missing File", "Please select a PDF file first.")
            return

        if not pwd:
            messagebox.showwarning("Missing Password", "Please enter a password in the password field.")
            return

        base_name = os.path.splitext(os.path.basename(path))[0]

        try:
            reader = PdfReader(path)

            if mode == "unlock":
                if reader.is_encrypted:
                    res = reader.decrypt(pwd)
                    if res == 0:
                        messagebox.showerror("Wrong Password", "The password you entered is incorrect for this PDF.")
                        return
                else:
                    messagebox.showinfo("Already Unlocked", "This PDF does not have a password.")
                    return

                writer = PdfWriter()
                for page in reader.pages:
                    writer.add_page(page)

                out_path = os.path.join(self.last_output_dir, f"{base_name}_Unlocked.pdf")
                with open(out_path, "wb") as f:
                    writer.write(f)

                self.set_status(f"Unlocked PDF saved as {os.path.basename(out_path)}", "#198754")
                messagebox.showinfo("PDF Unlocked", f"Password removed! Saved unlocked copy to:\n{out_path}")

            else:
                # Encrypt Mode
                if reader.is_encrypted:
                    messagebox.showwarning(
                        "Already Encrypted",
                        "This PDF is already password-protected. Unlock it first using the 'Remove Password' option before setting a new password.",
                    )
                    return

                writer = PdfWriter()
                for page in reader.pages:
                    writer.add_page(page)

                # Apply strong AES-256 encryption
                writer.encrypt(user_password=pwd, owner_password=pwd, algorithm="AES-256")

                out_path = os.path.join(self.last_output_dir, f"{base_name}_Protected.pdf")
                with open(out_path, "wb") as f:
                    writer.write(f)

                self.set_status(f"Encrypted PDF saved as {os.path.basename(out_path)}", "#0d6efd")
                messagebox.showinfo(
                    "PDF Encrypted",
                    f"Locked with AES-256 password protection!\n\nSaved protected copy to:\n{out_path}",
                )

        except Exception as e:
            self.set_status("Error processing PDF security.", "#dc3545")
            messagebox.showerror("Security Error", str(e))

    # ==========================================================================
    # TAB 4: IMAGES TO PDF
    # ==========================================================================
    def build_img2pdf_tab(self):
        tk.Label(
            self.tab_img2pdf,
            text="Convert & Combine Multiple Images into a Single PDF",
            font=("Segoe UI", 11, "bold"),
            bg="#ffffff",
            fg="#222222",
        ).pack(anchor="w", pady=(0, 8))

        btn_row = tk.Frame(self.tab_img2pdf, bg="#ffffff")
        btn_row.pack(fill="x", pady=(0, 8))

        ttk.Button(btn_row, text="Add Images...", command=self.add_images).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Move Up ↑", command=lambda: self.move_item(self.img_listbox, self.img_files, -1)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Move Down ↓", command=lambda: self.move_item(self.img_listbox, self.img_files, 1)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Remove", command=lambda: self.remove_item(self.img_listbox, self.img_files)).pack(side="left", padx=(0, 6))
        ttk.Button(btn_row, text="Clear All", command=lambda: self.clear_list(self.img_listbox, self.img_files)).pack(side="right")

        list_frame = tk.Frame(self.tab_img2pdf, bg="#ffffff")
        list_frame.pack(fill="both", expand=True, pady=(0, 8))

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.img_listbox = tk.Listbox(
            list_frame,
            font=("Segoe UI", 9),
            selectmode=tk.SINGLE,
            yscrollcommand=scrollbar.set,
            activestyle="none",
            bd=1,
            relief="solid",
        )
        self.img_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.img_listbox.yview)

        self.a4_fit_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            self.tab_img2pdf,
            text="Standardize all pages to A4 Portrait size with clean white margins (Best for printing/receipts)",
            variable=self.a4_fit_var,
        ).pack(anchor="w", pady=(0, 8))

        tk.Button(
            self.tab_img2pdf,
            text="Convert Images to Single PDF",
            font=("Segoe UI", 10, "bold"),
            bg="#0d6efd",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.run_images_to_pdf,
            pady=8,
        ).pack(fill="x")

    def add_images(self):
        files = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp *.bmp")],
        )
        for f in files:
            self.img_files.append(f)
            self.img_listbox.insert(tk.END, os.path.basename(f))
        self.set_status(f"Added {len(files)} image(s).", "#0d6efd")

    def run_images_to_pdf(self):
        if not self.img_files:
            messagebox.showwarning("No Images", "Please add at least one image first.")
            return

        save_path = filedialog.asksaveasfilename(
            initialdir=self.last_output_dir,
            initialfile="Scanned_Images.pdf",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
        )
        if not save_path:
            return

        try:
            pdf_pages = []
            a4_w, a4_h = 1240, 1754
            margin = 60

            for img_path in self.img_files:
                with Image.open(img_path) as raw_img:
                    img = ImageOps.exif_transpose(raw_img)
                    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                        rgba = img.convert("RGBA")
                        bg = Image.new("RGB", rgba.size, (255, 255, 255))
                        bg.paste(rgba, mask=rgba.split()[3])
                        img = bg
                    else:
                        img = img.convert("RGB")

                    if self.a4_fit_var.get():
                        canvas = Image.new("RGB", (a4_w, a4_h), (255, 255, 255))
                        img_copy = img.copy()
                        img_copy.thumbnail((a4_w - margin * 2, a4_h - margin * 2), Image.Resampling.LANCZOS)
                        iw, ih = img_copy.size
                        canvas.paste(img_copy, ((a4_w - iw) // 2, (a4_h - ih) // 2))
                        pdf_pages.append(canvas)
                    else:
                        pdf_pages.append(img.copy())

            first_page = pdf_pages[0]
            rest_pages = pdf_pages[1:]
            first_page.save(save_path, "PDF", resolution=150.0, save_all=True, append_images=rest_pages)

            self.last_output_dir = os.path.dirname(save_path)
            self.set_status(f"Created PDF with {len(pdf_pages)} page(s)!", "#198754")
            messagebox.showinfo("Success", f"Saved {len(pdf_pages)} image(s) into:\n{save_path}")

        except Exception as e:
            self.set_status("Error converting images to PDF.", "#dc3545")
            messagebox.showerror("Conversion Error", str(e))

    # ==========================================================================
    # SHARED HELPERS
    # ==========================================================================
    def move_item(self, listbox, data_list, direction):
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        new_idx = idx + direction
        if 0 <= new_idx < len(data_list):
            data_list[idx], data_list[new_idx] = data_list[new_idx], data_list[idx]
            text = listbox.get(idx)
            listbox.delete(idx)
            listbox.insert(new_idx, text)
            listbox.selection_set(new_idx)

    def remove_item(self, listbox, data_list):
        sel = listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        listbox.delete(idx)
        del data_list[idx]

    def clear_list(self, listbox, data_list):
        listbox.delete(0, tk.END)
        data_list.clear()

    def set_status(self, text, color="#333333"):
        self.status_label.config(text=text, fg=color)

    def open_output_folder(self):
        os.makedirs(self.last_output_dir, exist_ok=True)
        os.startfile(self.last_output_dir)


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFSwissArmyKnifeGUI(root)
    root.mainloop()


# ==============================================================================
# FILE 2: Save the lines below (without the # symbols) as "run_pdf_toolkit.bat"
#         in the exact same folder as "pdf_toolkit_gui.py"
# ==============================================================================
# @echo off
# cd /d "%~dp0"
# start "" pythonw pdf_toolkit_gui.py