"""Earthy — diário local de observações da natureza."""
from __future__ import annotations

import csv
import math
import sqlite3
import tkinter as tk
from datetime import date, datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from earthy_tools import export_backup, import_backup

VERSION = "2.0.0"
COLORS = {
    "bg": "#121a18", "panel": "#1b2622", "panel2": "#23332c", "line": "#34483e",
    "ink": "#edf4e9", "muted": "#a0b3a5", "leaf": "#9bd4a7", "leaf2": "#619a72",
    "gold": "#f1cd79", "water": "#8bc8c0", "soil": "#d3a783", "danger": "#d9796f",
}
CATEGORIES = ["Planta", "Animal", "Fungo", "Água", "Clima", "Paisagem", "Outro"]
HABITATS = ["Floresta", "Parque / jardim", "Praia / costa", "Rio / lago", "Montanha", "Área urbana", "Campo", "Outro"]


class EarthyApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"Earthy · Diário da Terra  {VERSION}")
        self.root.geometry("1320x850")
        self.root.minsize(1050, 700)
        self.root.configure(bg=COLORS["bg"])
        self.db_path = Path.home() / ".earthy" / "observations.sqlite3"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.search_var = tk.StringVar()
        self.category_var = tk.StringVar(value="Todas as categorias")
        self.favorites_only = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar()
        self._init_db()
        self._configure_style()
        self._build()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        self.category_var.trace_add("write", lambda *_: self.refresh())
        self.refresh()

    def _db(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._db() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY,
                observed_on TEXT NOT NULL,
                common_name TEXT NOT NULL,
                category TEXT NOT NULL,
                habitat TEXT NOT NULL,
                location TEXT NOT NULL DEFAULT '',
                latitude REAL,
                longitude REAL,
                notes TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            columns = {row[1] for row in db.execute("PRAGMA table_info(observations)")}
            if "is_favorite" not in columns:
                db.execute("ALTER TABLE observations ADD COLUMN is_favorite INTEGER NOT NULL DEFAULT 0")
            db.execute("CREATE INDEX IF NOT EXISTS idx_earthy_observed_on ON observations(observed_on DESC)")
            db.execute("CREATE INDEX IF NOT EXISTS idx_earthy_category ON observations(category)")

    def _configure_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Earthy.Treeview", background=COLORS["panel"], fieldbackground=COLORS["panel"], foreground=COLORS["ink"], rowheight=39, borderwidth=0, font=("TkDefaultFont", 9))
        style.configure("Earthy.Treeview.Heading", background=COLORS["panel"], foreground=COLORS["muted"], relief="flat", font=("TkDefaultFont", 8, "bold"), padding=(8, 11))
        style.map("Earthy.Treeview", background=[("selected", "#31493a")], foreground=[("selected", COLORS["ink"])])
        style.configure("Earthy.Vertical.TScrollbar", background=COLORS["panel2"], troughcolor=COLORS["bg"], bordercolor=COLORS["bg"], arrowcolor=COLORS["muted"])
        style.configure("Earthy.TCombobox", fieldbackground=COLORS["panel2"], background=COLORS["panel2"], foreground=COLORS["ink"], arrowcolor=COLORS["leaf"])

    def _build(self):
        top = tk.Frame(self.root, bg=COLORS["bg"], height=82)
        top.pack(fill="x", padx=28); top.pack_propagate(False)
        brand = tk.Frame(top, bg=COLORS["bg"]); brand.pack(side="left", pady=15)
        self.logo_image = None
        try:
            raw = tk.PhotoImage(file=str(Path(__file__).parent / "assets" / "earthy-logo.png"))
            self.logo_image = raw.subsample(max(1, raw.width() // 54), max(1, raw.height() // 54))
            tk.Label(brand, image=self.logo_image, bg=COLORS["bg"]).pack(side="left", padx=(0, 10))
        except (tk.TclError, OSError):
            badge = tk.Canvas(brand, width=48, height=48, bg=COLORS["bg"], highlightthickness=0)
            badge.create_oval(3, 3, 45, 45, fill="#367d9d", outline="")
            badge.create_arc(4, 4, 44, 44, start=20, extent=150, style="pieslice", fill=COLORS["leaf2"], outline="")
            badge.pack(side="left", padx=(0, 10))
        word = tk.Frame(brand, bg=COLORS["bg"]); word.pack(side="left")
        tk.Label(word, text="earthy", bg=COLORS["bg"], fg=COLORS["ink"], font=("TkDefaultFont", 20, "bold")).pack(anchor="w")
        tk.Label(word, text="PLANET JOURNAL", bg=COLORS["bg"], fg=COLORS["leaf"], font=("TkDefaultFont", 8, "bold")).pack(anchor="w")
        tk.Label(top, text="Pequenos encontros. Um planeta inteiro.", bg=COLORS["bg"], fg=COLORS["muted"], font=("TkDefaultFont", 10)).pack(side="right", padx=18)
        self._button(top, "＋  Nova observação", self.new_observation, accent=True).pack(side="right", pady=21)
        self._button(top, "◎  Atlas", self.open_atlas).pack(side="right", padx=7)
        self._button(top, "▤  Descobertas", self.open_discoveries).pack(side="right", padx=7)

        main = tk.Frame(self.root, bg=COLORS["bg"]); main.pack(fill="both", expand=True, padx=28, pady=(7, 10))
        intro = tk.Frame(main, bg=COLORS["bg"]); intro.pack(fill="x", pady=(0, 17))
        tk.Label(intro, text="UM CADERNO PARA O MUNDO VIVO", bg=COLORS["bg"], fg=COLORS["leaf"], font=("TkDefaultFont", 8, "bold")).pack(anchor="w")
        tk.Label(intro, text="Olhe de perto. Descubra a Terra.", bg=COLORS["bg"], fg=COLORS["ink"], font=("TkDefaultFont", 24, "bold")).pack(anchor="w", pady=(5, 2))
        tk.Label(intro, text="Registre espécies, lugares e momentos da natureza que passam pelo seu caminho.", bg=COLORS["bg"], fg=COLORS["muted"], font=("TkDefaultFont", 10)).pack(anchor="w")

        self.stats_row = tk.Frame(main, bg=COLORS["bg"]); self.stats_row.pack(fill="x", pady=(0, 15))
        self.stat_values = []
        for label, color in [("OBSERVAÇÕES", COLORS["leaf"]), ("NOMES REGISTRADOS", COLORS["gold"]), ("HABITATS EXPLORADOS", COLORS["water"])]:
            card = tk.Frame(self.stats_row, bg=COLORS["panel"], highlightbackground=COLORS["line"], highlightthickness=1, padx=16, pady=12)
            card.pack(side="left", fill="x", expand=True, padx=(0, 10))
            tk.Label(card, text=label, bg=COLORS["panel"], fg=COLORS["muted"], font=("TkDefaultFont", 8, "bold")).pack(anchor="w")
            val = tk.Label(card, text="0", bg=COLORS["panel"], fg=color, font=("TkDefaultFont", 22, "bold")); val.pack(anchor="w", pady=(3, 0))
            self.stat_values.append(val)
        self.stats_row.winfo_children()[-1].pack_configure(padx=(0, 0))

        lower = tk.Frame(main, bg=COLORS["bg"]); lower.pack(fill="both", expand=True)
        self.records_panel = tk.Frame(lower, bg=COLORS["panel"], highlightbackground=COLORS["line"], highlightthickness=1)
        self.records_panel.pack(side="left", fill="both", expand=True, padx=(0, 13))
        self.insights = tk.Frame(lower, bg=COLORS["panel"], width=305, highlightbackground=COLORS["line"], highlightthickness=1)
        self.insights.pack(side="left", fill="y"); self.insights.pack_propagate(False)
        self._build_records()
        self._build_insights()

        footer = tk.Frame(self.root, bg=COLORS["bg"], height=28); footer.pack(fill="x", padx=30); footer.pack_propagate(False)
        tk.Label(footer, textvariable=self.status_var, bg=COLORS["bg"], fg=COLORS["muted"], font=("TkDefaultFont", 8)).pack(side="left")
        tk.Label(footer, text="Dados guardados localmente  ·  sem conta, sem telemetria", bg=COLORS["bg"], fg=COLORS["muted"], font=("TkDefaultFont", 8)).pack(side="right")

    def _build_records(self):
        header = tk.Frame(self.records_panel, bg=COLORS["panel"]); header.pack(fill="x", padx=17, pady=(15, 11))
        tk.Label(header, text="CADERNO DE CAMPO", bg=COLORS["panel"], fg=COLORS["leaf"], font=("TkDefaultFont", 8, "bold")).pack(side="left")
        tools = tk.Frame(header, bg=COLORS["panel"]); tools.pack(side="right")
        self.search_entry = tk.Entry(tools, textvariable=self.search_var, width=23, bg=COLORS["panel2"], fg=COLORS["ink"], insertbackground=COLORS["ink"], relief="flat", font=("TkDefaultFont", 9))
        self.search_entry.pack(side="left", ipady=8, padx=(0, 8)); self.search_entry.insert(0, "")
        self.search_entry.configure(insertbackground=COLORS["leaf"])
        self.category_box = ttk.Combobox(tools, textvariable=self.category_var, values=["Todas as categorias"] + CATEGORIES, state="readonly", width=19, style="Earthy.TCombobox")
        self.category_box.pack(side="left")
        self.favorites_only.trace_add("write", lambda *_: self.refresh())

        table_wrap = tk.Frame(self.records_panel, bg=COLORS["panel"]); table_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 6))
        self.tree = ttk.Treeview(table_wrap, columns=("category", "habitat", "place", "date"), show="headings", style="Earthy.Treeview", selectmode="browse")
        for key,label,width in [("category","CATEGORIA",100),("habitat","HABITAT",145),("place","LUGAR",180),("date","DATA",105)]:
            self.tree.heading(key,text=label,anchor="w"); self.tree.column(key,width=width,minwidth=70,stretch=key=="place")
        self.tree.heading("#0", text="NOME", anchor="w")
        self.tree["columns"]=("category","habitat","place","date")
        self.tree.configure(show="tree headings")
        self.tree.column("#0",width=200,minwidth=135,stretch=True)
        self.tree.tag_configure("Plant",foreground=COLORS["leaf"]);self.tree.tag_configure("Animal",foreground=COLORS["gold"]);self.tree.tag_configure("Fungo",foreground=COLORS["soil"]);self.tree.tag_configure("Água",foreground=COLORS["water"])
        scroll=ttk.Scrollbar(table_wrap,orient="vertical",command=self.tree.yview,style="Earthy.Vertical.TScrollbar");self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left",fill="both",expand=True,padx=(5,0),pady=4);scroll.pack(side="right",fill="y",padx=(0,4),pady=4)
        self.tree.bind("<<TreeviewSelect>>",self._selection_changed);self.tree.bind("<Double-1>",lambda _e:self.edit_selected())
        actions=tk.Frame(self.records_panel,bg=COLORS["panel"]);actions.pack(fill="x",padx=17,pady=(3,13))
        self._button(actions,"Editar",self.edit_selected).pack(side="left",padx=(0,6));self._button(actions,"Remover",self.delete_selected).pack(side="left")
        self._button(actions,"♡ Favorito",self.toggle_favorite).pack(side="left",padx=(6,0))
        tk.Checkbutton(actions,text="Só favoritos",variable=self.favorites_only,bg=COLORS["panel"],fg=COLORS["muted"],selectcolor=COLORS["panel2"],activebackground=COLORS["panel"],activeforeground=COLORS["ink"]).pack(side="left",padx=8)
        self._button(actions,"Restaurar JSON",self.restore_json).pack(side="right",padx=(6,0))
        self._button(actions,"Backup JSON",self.backup_json).pack(side="right",padx=(6,0))
        self._button(actions,"⇩  Exportar CSV",self.export_csv).pack(side="right")

    def _build_insights(self):
        self.insight_title=tk.Label(self.insights,text="PULSO DO LUGAR",bg=COLORS["panel"],fg=COLORS["leaf"],font=("TkDefaultFont",8,"bold"))
        self.insight_title.pack(anchor="w",padx=18,pady=(17,6))
        tk.Label(self.insights,text="Registros por categoria",bg=COLORS["panel"],fg=COLORS["muted"],font=("TkDefaultFont",9)).pack(anchor="w",padx=18)
        self.chart=tk.Canvas(self.insights,bg=COLORS["panel"],height=190,highlightthickness=0);self.chart.pack(fill="x",padx=13,pady=(4,7))
        tk.Frame(self.insights,bg=COLORS["line"],height=1).pack(fill="x",padx=17,pady=5)
        tk.Label(self.insights,text="ÚLTIMO ENCONTRO",bg=COLORS["panel"],fg=COLORS["leaf"],font=("TkDefaultFont",8,"bold")).pack(anchor="w",padx=18,pady=(8,5))
        self.recent_name=tk.Label(self.insights,text="Ainda sem observações",bg=COLORS["panel"],fg=COLORS["ink"],font=("TkDefaultFont",12,"bold"),wraplength=255,justify="left")
        self.recent_name.pack(anchor="w",padx=18)
        self.recent_meta=tk.Label(self.insights,text="Seu primeiro registro começa com um olhar atento.",bg=COLORS["panel"],fg=COLORS["muted"],font=("TkDefaultFont",8),wraplength=255,justify="left")
        self.recent_meta.pack(anchor="w",padx=18,pady=(5,10))
        callout=tk.Frame(self.insights,bg=COLORS["panel2"],padx=12,pady=11);callout.pack(fill="x",padx=15,pady=(7,13))
        tk.Label(callout,text="✳",bg=COLORS["panel2"],fg=COLORS["gold"],font=("TkDefaultFont",19)).pack(side="left",padx=(0,9))
        tk.Label(callout,text="Cada registro ajuda você a notar os detalhes do mundo vivo ao redor.",bg=COLORS["panel2"],fg=COLORS["muted"],font=("TkDefaultFont",8),wraplength=205,justify="left").pack(side="left")

    def _button(self,parent,text,command,accent=False):
        return tk.Button(parent,text=text,command=command,bg=COLORS["leaf"] if accent else COLORS["panel2"],fg="#13201a" if accent else COLORS["ink"],activebackground="#b6e1bb" if accent else "#314239",activeforeground=COLORS["ink"],relief="flat",bd=0,padx=13,pady=8,font=("TkDefaultFont",9,"bold" if accent else "normal"),cursor="hand2")

    def refresh(self):
        if not hasattr(self,"tree"): return
        query=self.search_var.get().strip();category=self.category_var.get()
        sql="SELECT * FROM observations WHERE 1=1";args=[]
        if category!="Todas as categorias":sql+=" AND category=?";args.append(category)
        if self.favorites_only.get():sql+=" AND is_favorite=1"
        if query:
            sql+=" AND (common_name LIKE ? OR habitat LIKE ? OR location LIKE ? OR notes LIKE ?)";args.extend([f"%{query}%"]*4)
        sql+=" ORDER BY observed_on DESC,id DESC"
        with self._db() as db:
            rows=db.execute(sql,args).fetchall();all_rows=db.execute("SELECT common_name,category,habitat,observed_on,location FROM observations").fetchall()
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            icon=self._icon(row["category"])
            marker="★ " if row["is_favorite"] else ""
            self.tree.insert("","end",iid=str(row["id"]),text=f"{marker}{icon}  {row['common_name']}",values=(row["category"],row["habitat"],row["location"] or "—",self._format_date(row["observed_on"])),tags=(row["category"],))
        names={r["common_name"].strip().casefold() for r in all_rows if r["common_name"].strip()}
        habitats={r["habitat"] for r in all_rows if r["habitat"]}
        for label,value in zip(self.stat_values,(len(all_rows),len(names),len(habitats))):label.configure(text=str(value))
        self._draw_chart(all_rows)
        if all_rows:
            latest=max(all_rows,key=lambda r:(r["observed_on"],r["common_name"]))
            self.recent_name.configure(text=latest["common_name"])
            meta=" · ".join(x for x in [latest["category"],latest["habitat"],latest["location"]] if x)
            self.recent_meta.configure(text=f"{meta}\n{self._format_date(latest['observed_on'])}")
        else:
            self.recent_name.configure(text="Ainda sem observações")
            self.recent_meta.configure(text="Seu primeiro registro começa com um olhar atento.")
        label=f"{len(rows)} registro" if len(rows)==1 else f"{len(rows)} registros"
        self.status_var.set(label+(f"  ·  busca: {query}" if query else ""))

    def _draw_chart(self,rows):
        self.chart.delete("all");counts={c:0 for c in CATEGORIES}
        for row in rows:counts[row["category"]]=counts.get(row["category"],0)+1
        max_count=max(counts.values(),default=0);max_count=max(1,max_count)
        colors={"Planta":COLORS["leaf"],"Animal":COLORS["gold"],"Fungo":COLORS["soil"],"Água":COLORS["water"],"Clima":"#a6b8e0","Paisagem":"#c4ad8e","Outro":"#9eaa9d"}
        x0=88;top=16;bar_max=145;row_h=24
        for i,category in enumerate(CATEGORIES):
            y=top+i*row_h;self.chart.create_text(5,y+7,text=category,anchor="w",fill=COLORS["muted"],font=("TkDefaultFont",8))
            width=int(bar_max*counts.get(category,0)/max_count)
            self.chart.create_rectangle(x0,y,x0+bar_max,y+12,fill=COLORS["panel2"],outline="")
            if width:self.chart.create_rectangle(x0,y,x0+max(4,width),y+12,fill=colors.get(category,COLORS["leaf"]),outline="")
            self.chart.create_text(x0+bar_max+8,y+6,text=str(counts.get(category,0)),anchor="w",fill=COLORS["ink"],font=("TkDefaultFont",8))

    def _icon(self,category):return {"Planta":"♧","Animal":"✦","Fungo":"◉","Água":"≈","Clima":"☼","Paisagem":"△","Outro":"•"}.get(category,"•")
    def _format_date(self,iso):
        try:return datetime.strptime(iso,"%Y-%m-%d").strftime("%d/%m/%Y")
        except (ValueError,TypeError):return iso

    def _selected_id(self):
        selection=self.tree.selection()
        return int(selection[0]) if selection else None

    def _selection_changed(self,_event=None):
        # Keep the observation context visible without opening another dialog.
        pass

    def new_observation(self):self._observation_form()
    def edit_selected(self):
        entry_id=self._selected_id()
        if not entry_id:messagebox.showinfo("Escolha um registro","Selecione uma observação para editar.",parent=self.root);return
        with self._db() as db:row=db.execute("SELECT * FROM observations WHERE id=?",(entry_id,)).fetchone()
        if row:self._observation_form(row)

    def _observation_form(self,row=None):
        win=tk.Toplevel(self.root);win.title("Editar observação" if row else "Nova observação");win.configure(bg=COLORS["panel"]);win.transient(self.root);win.grab_set();win.resizable(False,False)
        wrap=tk.Frame(win,bg=COLORS["panel"],padx=23,pady=20);wrap.pack(fill="both",expand=True)
        tk.Label(wrap,text="REGISTRO DE CAMPO",bg=COLORS["panel"],fg=COLORS["leaf"],font=("TkDefaultFont",8,"bold")).grid(row=0,column=0,columnspan=2,sticky="w")
        tk.Label(wrap,text="Conte o que encontrou.",bg=COLORS["panel"],fg=COLORS["ink"],font=("TkDefaultFont",17,"bold")).grid(row=1,column=0,columnspan=2,sticky="w",pady=(5,15))
        entries={}
        def field(label,key,r,default="",values=None):
            tk.Label(wrap,text=label,bg=COLORS["panel"],fg=COLORS["muted"],font=("TkDefaultFont",8,"bold")).grid(row=r,column=0,columnspan=2,sticky="w",pady=(6,3))
            if values:
                var=tk.StringVar(value=default or values[0]);widget=ttk.Combobox(wrap,textvariable=var,values=values,state="readonly",width=47,style="Earthy.TCombobox");widget.grid(row=r+1,column=0,columnspan=2,sticky="ew",ipady=4)
                entries[key]=var
            else:
                widget=tk.Entry(wrap,bg=COLORS["panel2"],fg=COLORS["ink"],insertbackground=COLORS["leaf"],relief="flat",font=("TkDefaultFont",9),width=48);widget.insert(0,default);widget.grid(row=r+1,column=0,columnspan=2,sticky="ew",ipady=7)
                entries[key]=widget
        field("NOME COMUM OU DESCRIÇÃO","common_name",2,row["common_name"] if row else "")
        field("CATEGORIA","category",4,row["category"] if row else "Planta",CATEGORIES)
        field("HABITAT","habitat",6,row["habitat"] if row else "Parque / jardim",HABITATS)
        field("LOCAL","location",8,row["location"] if row else "")
        field("DATA (AAAA-MM-DD)","observed_on",10,row["observed_on"] if row else date.today().isoformat())
        field("LATITUDE (OPCIONAL)","latitude",12,str(row["latitude"]) if row and row["latitude"] is not None else "")
        field("LONGITUDE (OPCIONAL)","longitude",14,str(row["longitude"]) if row and row["longitude"] is not None else "")
        tk.Label(wrap,text="NOTAS",bg=COLORS["panel"],fg=COLORS["muted"],font=("TkDefaultFont",8,"bold")).grid(row=16,column=0,columnspan=2,sticky="w",pady=(7,3))
        notes=tk.Text(wrap,height=4,width=48,bg=COLORS["panel2"],fg=COLORS["ink"],insertbackground=COLORS["leaf"],relief="flat",font=("TkDefaultFont",9),padx=8,pady=7);notes.grid(row=17,column=0,columnspan=2,sticky="ew")
        if row:notes.insert("1.0",row["notes"])
        def value(key):
            item=entries[key];return item.get().strip()
        def save():
            name=value("common_name");day=value("observed_on");lat_raw=value("latitude");lon_raw=value("longitude")
            if not name:messagebox.showerror("Falta um nome","Informe um nome ou uma descrição curta.",parent=win);return
            try:datetime.strptime(day,"%Y-%m-%d")
            except ValueError:messagebox.showerror("Data inválida","Use o formato AAAA-MM-DD.",parent=win);return
            try:
                lat=float(lat_raw) if lat_raw else None;lon=float(lon_raw) if lon_raw else None
                if (lat is None)!=(lon is None):raise ValueError("Preencha latitude e longitude juntas.")
                if lat is not None and not (-90<=lat<=90 and -180<=lon<=180):raise ValueError("Latitude vai de −90 a 90; longitude, de −180 a 180.")
            except ValueError as exc:messagebox.showerror("Coordenadas inválidas",str(exc),parent=win);return
            data=(day,name,value("category"),value("habitat"),value("location"),lat,lon,notes.get("1.0","end-1c").strip())
            with self._db() as db:
                if row:db.execute("UPDATE observations SET observed_on=?,common_name=?,category=?,habitat=?,location=?,latitude=?,longitude=?,notes=? WHERE id=?",(*data,row["id"]))
                else:db.execute("INSERT INTO observations (observed_on,common_name,category,habitat,location,latitude,longitude,notes) VALUES (?,?,?,?,?,?,?,?)",data)
            win.destroy();self.refresh()
        buttons=tk.Frame(wrap,bg=COLORS["panel"]);buttons.grid(row=18,column=0,columnspan=2,sticky="e",pady=(14,0))
        tk.Button(buttons,text="Cancelar",command=win.destroy,bg=COLORS["panel2"],fg=COLORS["ink"],relief="flat",padx=14,pady=8,cursor="hand2").pack(side="left",padx=(0,8))
        tk.Button(buttons,text="Salvar observação",command=save,bg=COLORS["leaf"],fg="#13201a",relief="flat",padx=14,pady=8,font=("TkDefaultFont",9,"bold"),cursor="hand2").pack(side="left")
        wrap.columnconfigure(0,weight=1);win.bind("<Escape>",lambda _e:win.destroy())

    def delete_selected(self):
        entry_id=self._selected_id()
        if not entry_id:messagebox.showinfo("Escolha um registro","Selecione uma observação para remover.",parent=self.root);return
        if not messagebox.askyesno("Remover observação?","Este registro será removido do caderno local.",parent=self.root):return
        with self._db() as db:db.execute("DELETE FROM observations WHERE id=?",(entry_id,))
        self.refresh()

    def toggle_favorite(self):
        entry_id=self._selected_id()
        if not entry_id:
            messagebox.showinfo("Escolha um registro","Selecione uma observação para marcar como favorita.",parent=self.root);return
        with self._db() as db:
            db.execute("UPDATE observations SET is_favorite=CASE is_favorite WHEN 1 THEN 0 ELSE 1 END WHERE id=?",(entry_id,))
        self.refresh()

    def backup_json(self):
        path=filedialog.asksaveasfilename(title="Salvar backup do Earthy",defaultextension=".json",filetypes=[("Backup JSON","*.json")],initialfile="earthy-backup.json",parent=self.root)
        if not path:return
        try:
            with self._db() as db:count=export_backup(db,Path(path))
            messagebox.showinfo("Backup concluído",f"{count} observações salvas em JSON.",parent=self.root)
        except (OSError,ValueError,sqlite3.Error) as exc:messagebox.showerror("Falha no backup",str(exc),parent=self.root)

    def restore_json(self):
        path=filedialog.askopenfilename(title="Restaurar backup do Earthy",filetypes=[("Backup JSON","*.json")],parent=self.root)
        if not path:return
        if not messagebox.askyesno("Importar observações?","Os registros do backup serão adicionados ao seu caderno. Registros idênticos serão ignorados.",parent=self.root):return
        try:
            with self._db() as db:count=import_backup(db,Path(path))
            self.refresh()
            messagebox.showinfo("Importação concluída",f"{count} novas observações importadas.",parent=self.root)
        except (OSError,ValueError,sqlite3.Error) as exc:messagebox.showerror("Backup inválido",str(exc),parent=self.root)

    def open_atlas(self):
        with self._db() as db:
            rows=db.execute("SELECT common_name,category,location,latitude,longitude FROM observations WHERE latitude IS NOT NULL AND longitude IS NOT NULL ORDER BY observed_on DESC").fetchall()
        win=tk.Toplevel(self.root);win.title("Earthy · Atlas de encontros");win.geometry("980x560");win.configure(bg=COLORS["bg"])
        tk.Label(win,text="ATLAS DE ENCONTROS",bg=COLORS["bg"],fg=COLORS["leaf"],font=("TkDefaultFont",10,"bold")).pack(anchor="w",padx=25,pady=(20,4))
        tk.Label(win,text=f"{len(rows)} registros com coordenadas · projeção esquemática latitude/longitude",bg=COLORS["bg"],fg=COLORS["muted"]).pack(anchor="w",padx=25)
        canvas=tk.Canvas(win,bg=COLORS["panel"],highlightthickness=1,highlightbackground=COLORS["line"]);canvas.pack(fill="both",expand=True,padx=25,pady=20)
        def redraw(_event=None):
            canvas.delete("all");w=canvas.winfo_width();h=canvas.winfo_height();pad=35
            for lon in range(-180,181,60):
                x=pad+(lon+180)/360*(w-2*pad);canvas.create_line(x,pad,x,h-pad,fill=COLORS["line"]);canvas.create_text(x,h-14,text=f"{lon}°",fill=COLORS["muted"],font=("TkDefaultFont",8))
            for lat in range(-90,91,30):
                y=pad+(90-lat)/180*(h-2*pad);canvas.create_line(pad,y,w-pad,y,fill=COLORS["line"]);canvas.create_text(16,y,text=f"{lat}°",fill=COLORS["muted"],font=("TkDefaultFont",8))
            for row in rows:
                x=pad+(row["longitude"]+180)/360*(w-2*pad);y=pad+(90-row["latitude"])/180*(h-2*pad)
                dot=canvas.create_oval(x-6,y-6,x+6,y+6,fill=COLORS["leaf"],outline=COLORS["ink"],width=1)
                info=f"{row['common_name']} · {row['category']} · {row['location'] or 'sem local'}"
                canvas.tag_bind(dot,"<Button-1>",lambda _e,text=info:messagebox.showinfo("Encontro no atlas",text,parent=win))
            if not rows:canvas.create_text(w/2,h/2,text="Adicione coordenadas a uma observação para vê-la aqui.",fill=COLORS["muted"])
        canvas.bind("<Configure>",redraw)

    def open_discoveries(self):
        with self._db() as db:
            months=db.execute("SELECT substr(observed_on,1,7) AS month,COUNT(*) AS total FROM observations GROUP BY month ORDER BY month DESC LIMIT 6").fetchall()
            places=db.execute("SELECT habitat,COUNT(*) AS total FROM observations GROUP BY habitat ORDER BY total DESC,habitat LIMIT 6").fetchall()
            favorites=db.execute("SELECT COUNT(*) FROM observations WHERE is_favorite=1").fetchone()[0]
        win=tk.Toplevel(self.root);win.title("Earthy · Descobertas");win.geometry("600x600");win.configure(bg=COLORS["bg"])
        tk.Label(win,text="SEU CAMINHO PELO MUNDO VIVO",bg=COLORS["bg"],fg=COLORS["leaf"],font=("TkDefaultFont",10,"bold")).pack(anchor="w",padx=25,pady=(23,8))
        tk.Label(win,text=f"{favorites} observações favoritas",bg=COLORS["bg"],fg=COLORS["gold"],font=("TkDefaultFont",16,"bold")).pack(anchor="w",padx=25)
        for title,records in [("REGISTROS POR MÊS",months),("HABITATS MAIS VISITADOS",places)]:
            tk.Label(win,text=title,bg=COLORS["bg"],fg=COLORS["muted"],font=("TkDefaultFont",9,"bold")).pack(anchor="w",padx=25,pady=(22,8))
            for row in records:
                label=row[0] or "Sem informação";total=row[1]
                line=tk.Frame(win,bg=COLORS["panel"],padx=12,pady=5);line.pack(fill="x",padx=25,pady=2)
                tk.Label(line,text=label,bg=COLORS["panel"],fg=COLORS["ink"]).pack(side="left")
                tk.Label(line,text=str(total),bg=COLORS["panel"],fg=COLORS["leaf"],font=("TkDefaultFont",9,"bold")).pack(side="right")
        if not months:tk.Label(win,text="Seu painel cresce conforme você registra novos encontros.",bg=COLORS["bg"],fg=COLORS["muted"]).pack(pady=15)

    def export_csv(self):
        path=filedialog.asksaveasfilename(title="Exportar caderno de campo",defaultextension=".csv",filetypes=[("Planilha CSV","*.csv")],initialfile="earthy-observacoes.csv",parent=self.root)
        if not path:return
        with self._db() as db:rows=db.execute("SELECT observed_on,common_name,category,habitat,location,latitude,longitude,notes FROM observations ORDER BY observed_on,id").fetchall()
        try:
            with open(path,"w",newline="",encoding="utf-8-sig") as file:
                writer=csv.writer(file);writer.writerow(["data","nome","categoria","habitat","local","latitude","longitude","notas"])
                writer.writerows([tuple(row) for row in rows])
            messagebox.showinfo("Exportação concluída",f"{len(rows)} observações exportadas.",parent=self.root)
        except OSError as exc:messagebox.showerror("Falha ao exportar",str(exc),parent=self.root)


def main():
    root=tk.Tk();EarthyApp(root);root.mainloop()


if __name__ == "__main__":main()

