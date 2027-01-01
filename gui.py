
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from config import *
from storage import Storage
from services import RestaurantService


class RestaurantApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Restaurant Table Queue and Wait Time Estimator")
        self.geometry("1150x750")
        self.minsize(900, 600)
        self.configure(bg="#F7F1E8")

        self.storage = Storage()
        self.service = RestaurantService(self.storage)

        self.colors = {
            "maroon": "#642D35",
            "dark": "#3D2025",
            "gold": "#C49A45",
            "cream": "#FFFDF8",
            "background": "#F7F1E8",
            "green": "#39745A",
            "red": "#B94A48",
            "text": "#35272A",
            "muted": "#817477"
        }

        self.setup_styles()
        self.create_gui()
        self.refresh()

    # ---------------- STYLES ----------------

    def setup_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TNotebook",
            background=self.colors["background"],
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background="#E8DCD1",
            foreground=self.colors["dark"],
            padding=(20, 12),
            font=("Arial", 10, "bold")
        )

        style.map(
            "TNotebook.Tab",
            background=[("selected", self.colors["maroon"])],
            foreground=[("selected", "white")]
        )

        style.configure(
            "Treeview",
            background="white",
            foreground=self.colors["text"],
            rowheight=35,
            fieldbackground="white",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background=self.colors["maroon"],
            foreground="white",
            font=("Arial", 10, "bold"),
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", "#E8D5B5")],
            foreground=[("selected", self.colors["dark"])]
        )

        style.configure(
            "Vertical.TScrollbar",
            background=self.colors["gold"],
            troughcolor="#E8DCD1"
        )

    # ---------------- SCROLLABLE PAGE ----------------

    def create_scrollable_page(self, parent):

        outer = tk.Frame(parent, bg=self.colors["background"])

        canvas = tk.Canvas(
            outer,
            bg=self.colors["background"],
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            outer,
            orient="vertical",
            command=canvas.yview
        )

        inner = tk.Frame(
            canvas,
            bg=self.colors["background"]
        )

        window_id = canvas.create_window(
            (0, 0),
            window=inner,
            anchor="nw"
        )

        inner.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfig(
                window_id,
                width=event.width
            )
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def mouse_wheel(event):
            canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

        def bind_wheel(event):
            canvas.bind_all("<MouseWheel>", mouse_wheel)

        def unbind_wheel(event):
            canvas.unbind_all("<MouseWheel>")

        canvas.bind("<Enter>", bind_wheel)
        canvas.bind("<Leave>", unbind_wheel)

        outer.canvas = canvas

        return outer, inner

    # ---------------- MAIN GUI ----------------

    def create_gui(self):

        header = tk.Frame(
            self,
            bg=self.colors["maroon"],
            height=90
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="RESTAURANT MANAGEMENT SYSTEM",
            bg=self.colors["maroon"],
            fg="white",
            font=("Arial", 21, "bold")
        ).pack(pady=(18, 3))

        tk.Label(
            header,
            text="Table Queue & Waiting Time Estimator",
            bg=self.colors["maroon"],
            fg="#F2D9A6",
            font=("Arial", 10)
        ).pack()

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=12)

        self.dashboard_outer, self.dashboard_page = (
            self.create_scrollable_page(self.tabs)
        )

        self.queue_outer, self.queue_page = (
            self.create_scrollable_page(self.tabs)
        )

        self.table_outer, self.table_page = (
            self.create_scrollable_page(self.tabs)
        )

        self.tabs.add(self.dashboard_outer, text="Dashboard")
        self.tabs.add(self.queue_outer, text="Customer Queue")
        self.tabs.add(self.table_outer, text="Table Management")

        self.create_dashboard()
        self.create_queue_page()
        self.create_table_page()

    # ---------------- HELPER METHODS ----------------

    def get_value(self, item, key, default=None):

        if isinstance(item, dict):
            return item.get(key, default)

        return getattr(item, key, default)

    def get_parties(self):
        return self.storage.get_parties() or []

    def get_tables(self):
        return self.storage.get_tables() or []

    def get_occupied_party(self, table_id):

        for party in self.get_parties():

            if (
                self.get_value(party, "table_id") == table_id
                and self.get_value(party, "status") == "Seated"
            ):
                return party

        return None

    def table_is_occupied(self, table):

        occupied_until = self.get_value(table, "occupied_until")

        if not occupied_until:
            return False

        try:
            if isinstance(occupied_until, datetime):
                end_time = occupied_until
            else:
                end_time = datetime.fromisoformat(
                    str(occupied_until)
                )

            return end_time > datetime.now()

        except (ValueError, TypeError):
            return False

    def get_wait_time(self, party):

        try:
            estimates = self.service.get_waiting_estimates()

            party_id = self.get_value(party, "party_id")

            if isinstance(estimates, dict):
                value = estimates.get(party_id)

                if value is not None:
                    return str(value)

            for item in estimates:

                if isinstance(item, dict):
                    item_id = item.get("party_id")
                    if item_id == party_id:
                        return str(
                            item.get(
                                "wait_minutes",
                                item.get("wait_time", "Calculating")
                            )
                        )

                elif isinstance(item, (tuple, list)) and len(item) >= 2:

                    first = item[0]
                    second = item[1]

                    if self.get_value(first, "party_id") == party_id:
                        return str(second)

                    if first == party_id:
                        return str(second)

                elif self.get_value(item, "party_id") == party_id:
                    return str(
                        self.get_value(
                            item,
                            "wait_minutes",
                            "Calculating"
                        )
                    )

        except Exception:
            pass

        return "Calculating"

    def make_button(self, parent, text, command, color=None):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color or self.colors["maroon"],
            fg="white",
            activebackground=self.colors["gold"],
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=9
        )

    # ---------------- DASHBOARD ----------------

    def create_dashboard(self):

        page = self.dashboard_page

        tk.Label(
            page,
            text="Restaurant Dashboard",
            bg=self.colors["background"],
            fg=self.colors["dark"],
            font=("Arial", 22, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 5))

        tk.Label(
            page,
            text="Overview of restaurant tables and customer queue",
            bg=self.colors["background"],
            fg=self.colors["muted"],
            font=("Arial", 10)
        ).pack(anchor="w", padx=25, pady=(0, 20))

        cards_frame = tk.Frame(
            page,
            bg=self.colors["background"]
        )
        cards_frame.pack(fill="x", padx=15)

        self.dashboard_values = {}

        cards = [
            ("Total Tables", "total", self.colors["maroon"]),
            ("Occupied Tables", "occupied", self.colors["red"]),
            ("Available Tables", "available", self.colors["green"]),
            ("Waiting Customers", "waiting", self.colors["gold"])
        ]

        for index, (title, key, color) in enumerate(cards):

            card = tk.Frame(
                cards_frame,
                bg=self.colors["cream"],
                highlightbackground="#E5D8C8",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                padx=8,
                pady=10,
                sticky="nsew"
            )

            cards_frame.grid_columnconfigure(index, weight=1)

            tk.Label(
                card,
                text=title,
                bg=self.colors["cream"],
                fg=self.colors["muted"],
                font=("Arial", 10, "bold")
            ).pack(pady=(18, 5))

            value_label = tk.Label(
                card,
                text="0",
                bg=self.colors["cream"],
                fg=color,
                font=("Arial", 28, "bold")
            )
            value_label.pack(pady=(0, 18))

            self.dashboard_values[key] = value_label

        summary = tk.Frame(
            page,
            bg=self.colors["cream"],
            highlightbackground="#E5D8C8",
            highlightthickness=1
        )
        summary.pack(fill="x", padx=25, pady=20)

        tk.Label(
            summary,
            text="Restaurant Overview",
            bg=self.colors["cream"],
            fg=self.colors["dark"],
            font=("Arial", 15, "bold")
        ).pack(anchor="w", padx=20, pady=(18, 8))

        self.dashboard_summary = tk.Label(
            summary,
            text="Loading restaurant information...",
            bg=self.colors["cream"],
            fg=self.colors["text"],
            font=("Arial", 11),
            justify="left"
        )
        self.dashboard_summary.pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

        self.make_button(
            page,
            "Refresh Dashboard",
            self.refresh,
            self.colors["green"]
        ).pack(anchor="w", padx=25, pady=10)

    # ---------------- CUSTOMER QUEUE PAGE ----------------

    def create_queue_page(self):

        page = self.queue_page

        tk.Label(
            page,
            text="Customer Queue Management",
            bg=self.colors["background"],
            fg=self.colors["dark"],
            font=("Arial", 21, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 15))

        form = tk.Frame(
            page,
            bg=self.colors["cream"],
            highlightbackground="#E5D8C8",
            highlightthickness=1
        )
        form.pack(fill="x", padx=25, pady=10)

        tk.Label(
            form,
            text="Add New Customer",
            bg=self.colors["cream"],
            fg=self.colors["dark"],
            font=("Arial", 14, "bold")
        ).grid(row=0, column=0, columnspan=2,
               sticky="w", padx=20, pady=15)

        tk.Label(
            form,
            text="Customer Name",
            bg=self.colors["cream"],
            fg=self.colors["text"],
            font=("Arial", 10, "bold")
        ).grid(row=1, column=0, sticky="w", padx=20, pady=8)

        self.name_entry = tk.Entry(
            form,
            font=("Arial", 11),
            width=30,
            relief="solid",
            bd=1
        )
        self.name_entry.grid(
            row=2, column=0,
            padx=20, pady=(0, 15),
            sticky="w"
        )

        tk.Label(
            form,
            text="Number of Guests",
            bg=self.colors["cream"],
            fg=self.colors["text"],
            font=("Arial", 10, "bold")
        ).grid(row=1, column=1, sticky="w", padx=20, pady=8)

        self.guests_entry = tk.Entry(
            form,
            font=("Arial", 11),
            width=20,
            relief="solid",
            bd=1
        )
        self.guests_entry.grid(
            row=2, column=1,
            padx=20, pady=(0, 15),
            sticky="w"
        )

        self.make_button(
            form,
            "Add Customer",
            self.add_customer,
            self.colors["green"]
        ).grid(
            row=3, column=0,
            padx=20, pady=15,
            sticky="w"
        )

        queue_heading = tk.Frame(
            page,
            bg=self.colors["background"]
        )
        queue_heading.pack(fill="x", padx=25, pady=(20, 5))

        tk.Label(
            queue_heading,
            text="Customer Waiting List",
            bg=self.colors["background"],
            fg=self.colors["dark"],
            font=("Arial", 15, "bold")
        ).pack(side="left")

        self.make_button(
            queue_heading,
            "Refresh Queue",
            self.refresh,
            self.colors["green"]
        ).pack(side="right")

        tree_frame = tk.Frame(page, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=25, pady=10)

        columns = (
            "name",
            "guests",
            "arrival",
            "wait",
            "status"
        )

        self.queue_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=9
        )

        self.queue_tree.heading("name", text="Customer Name")
        self.queue_tree.heading("guests", text="Guests")
        self.queue_tree.heading("arrival", text="Arrival Time")
        self.queue_tree.heading("wait", text="Estimated Wait")
        self.queue_tree.heading("status", text="Status")

        self.queue_tree.column("name", width=190)
        self.queue_tree.column("guests", width=90, anchor="center")
        self.queue_tree.column("arrival", width=160, anchor="center")
        self.queue_tree.column("wait", width=150, anchor="center")
        self.queue_tree.column("status", width=120, anchor="center")

        tree_scroll = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.queue_tree.yview
        )

        self.queue_tree.configure(
            yscrollcommand=tree_scroll.set
        )

        self.queue_tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        tree_scroll.pack(side="right", fill="y")

        self.make_button(
            page,
            "Seat Next Party",
            self.seat_next,
            self.colors["maroon"]
        ).pack(anchor="w", padx=25, pady=15)

    # ---------------- TABLE MANAGEMENT PAGE ----------------

    def create_table_page(self):

        page = self.table_page

        tk.Label(
            page,
            text="Table Management",
            bg=self.colors["background"],
            fg=self.colors["dark"],
            font=("Arial", 21, "bold")
        ).pack(anchor="w", padx=25, pady=(25, 10))

        top = tk.Frame(
            page,
            bg=self.colors["background"]
        )
        top.pack(fill="x", padx=25, pady=10)

        tk.Label(
            top,
            text="Current table availability",
            bg=self.colors["background"],
            fg=self.colors["muted"],
            font=("Arial", 10)
        ).pack(side="left")

        self.make_button(
            top,
            "Refresh Tables",
            self.refresh,
            self.colors["green"]
        ).pack(side="right")

        self.table_summary = tk.Label(
            page,
            text="",
            bg=self.colors["background"],
            fg=self.colors["text"],
            font=("Arial", 11, "bold")
        )
        self.table_summary.pack(anchor="w", padx=25, pady=8)

        self.table_cards_frame = tk.Frame(
            page,
            bg=self.colors["background"]
        )
        self.table_cards_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

    # ---------------- ADD CUSTOMER ----------------

    def add_customer(self):

        name = self.name_entry.get().strip()
        guests_text = self.guests_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "Missing Information",
                "Please enter customer name."
            )
            return

        try:
            guests = int(guests_text)

            if guests <= 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Guests",
                "Please enter a valid number of guests."
            )
            return

        try:

            self.service.add_party(name, guests)

            self.name_entry.delete(0, tk.END)
            self.guests_entry.delete(0, tk.END)

            self.refresh()

            messagebox.showinfo(
                "Success",
                "Customer added to waiting queue successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "Unable to Add Customer",
                str(error)
            )

    # ---------------- SEAT NEXT PARTY ----------------

    def seat_next(self):

        try:

            result = self.service.seat_next_party()

            if result is None:
                messagebox.showinfo(
                    "Queue Empty",
                    "There are no customers waiting in the queue."
                )
                self.refresh()
                return

            self.refresh()

            messagebox.showinfo(
                "Customer Seated",
                "Next waiting customer has been assigned a table."
            )

        except Exception as error:

            messagebox.showerror(
                "Seating Error",
                str(error)
            )

    # ---------------- COMPLETE SERVICE ----------------

    def complete_selected_table(self, table_id):

        try:

            self.service.complete_table(table_id)

            self.refresh()

            messagebox.showinfo(
                "Service Completed",
                f"Service for table {table_id} has been completed."
            )

        except Exception as error:

            messagebox.showerror(
                "Unable to Complete",
                str(error)
            )

    # ---------------- REFRESH QUEUE ----------------

    def refresh_queue(self):

        for item in self.queue_tree.get_children():
            self.queue_tree.delete(item)

        parties = self.get_parties()

        for party in parties:

            status = self.get_value(
                party, "status", "Waiting"
            )

            if status != "Waiting":
                continue

            name = self.get_value(party, "name", "Unknown")
            guests = self.get_value(party, "guests", 0)
            arrival = self.get_value(party, "arrival_time", "")

            if isinstance(arrival, str):
                try:
                    arrival = datetime.fromisoformat(arrival)
                except ValueError:
                    pass

            if isinstance(arrival, datetime):
                arrival_text = arrival.strftime("%I:%M %p")
            else:
                arrival_text = str(arrival)

            wait = self.get_wait_time(party)

            self.queue_tree.insert(
                "",
                "end",
                values=(
                    name,
                    guests,
                    arrival_text,
                    wait,
                    status
                )
            )

    # ---------------- REFRESH TABLES ----------------

    def refresh_tables(self):

        for widget in self.table_cards_frame.winfo_children():
            widget.destroy()

        tables = self.get_tables()

        for index, table in enumerate(tables):

            table_id = self.get_value(
                table, "table_id", f"T{index + 1}"
            )

            capacity = self.get_value(
                table, "capacity", 0
            )

            occupied = self.table_is_occupied(table)
            party = self.get_occupied_party(table_id)

            if occupied:

                status_text = "OCCUPIED"
                status_color = self.colors["red"]

                customer_name = (
                    self.get_value(party, "name", "Customer")
                    if party else "Customer Seated"
                )

            else:

                status_text = "AVAILABLE"
                status_color = self.colors["green"]
                customer_name = "No customer"

            card = tk.Frame(
                self.table_cards_frame,
                bg=self.colors["cream"],
                highlightbackground="#E5D8C8",
                highlightthickness=1
            )

            card.grid(
                row=index // 4,
                column=index % 4,
                padx=8,
                pady=10,
                sticky="nsew"
            )

            self.table_cards_frame.grid_columnconfigure(
                index % 4,
                weight=1
            )

            tk.Label(
                card,
                text=table_id,
                bg=self.colors["cream"],
                fg=self.colors["dark"],
                font=("Arial", 17, "bold")
            ).pack(pady=(15, 5))

            tk.Label(
                card,
                text=f"Capacity: {capacity} Guests",
                bg=self.colors["cream"],
                fg=self.colors["muted"],
                font=("Arial", 10)
            ).pack(pady=4)

            tk.Label(
                card,
                text=status_text,
                bg=self.colors["cream"],
                fg=status_color,
                font=("Arial", 11, "bold")
            ).pack(pady=5)

            tk.Label(
                card,
                text=customer_name,
                bg=self.colors["cream"],
                fg=self.colors["text"],
                font=("Arial", 10)
            ).pack(pady=5)

            if occupied:

                self.make_button(
                    card,
                    "Complete Service",
                    lambda tid=table_id: self.complete_selected_table(tid),
                    self.colors["maroon"]
                ).pack(padx=10, pady=(8, 15), fill="x")

            else:

                tk.Label(
                    card,
                    text="Ready for next customer",
                    bg=self.colors["cream"],
                    fg=self.colors["green"],
                    font=("Arial", 9)
                ).pack(pady=(8, 15))

        available = sum(
            1 for table in tables
            if not self.table_is_occupied(table)
        )

        occupied = len(tables) - available

        self.table_summary.config(
            text=(
                f"Total Tables: {len(tables)}     "
                f"Available: {available}     "
                f"Occupied: {occupied}"
            )
        )

    # ---------------- REFRESH DASHBOARD ----------------

    def refresh_dashboard(self):

        tables = self.get_tables()
        parties = self.get_parties()

        total = len(tables)

        occupied = sum(
            1 for table in tables
            if self.table_is_occupied(table)
        )

        available = total - occupied

        waiting = sum(
            1 for party in parties
            if self.get_value(party, "status") == "Waiting"
        )

        self.dashboard_values["total"].config(text=str(total))
        self.dashboard_values["occupied"].config(text=str(occupied))
        self.dashboard_values["available"].config(text=str(available))
        self.dashboard_values["waiting"].config(text=str(waiting))

        self.dashboard_summary.config(
            text=(
                f"Total restaurant tables: {total}\n\n"
                f"Currently occupied tables: {occupied}\n\n"
                f"Currently available tables: {available}\n\n"
                f"Customers waiting in queue: {waiting}"
            )
        )

    # ---------------- REFRESH ALL ----------------

    def refresh(self):

        try:

            self.refresh_queue()
            self.refresh_tables()
            self.refresh_dashboard()

        except Exception as error:

            messagebox.showerror(
                "Refresh Error",
                f"Unable to refresh system data:\n{error}"
            )


if __name__ == "__main__":

    app = RestaurantApp()
    app.mainloop()
