from tkinter import *
import Agregator

from tkinter import ttk

root = Tk()
root.title("Анализ параметров кустовой площадки №20 добывающих скважин")
root.geometry("2500x400")

# определяем данные для отображения
Agregator.tk_data

# определяем столбцы
columns = ("Скважина", "Date", "Диаметр штуцера, мм", "Давление в линии, кПа",	"Давление на буфере, МПа",	"Частота СЧП, Гц",	"Давление на приеме насоса, МПа", "Температура в линии, °С", "Давление на выкиде насоса, МПа")

tree = ttk.Treeview(columns=columns, show="headings")
tree.pack(fill=BOTH, expand=1)

for column in columns:
    tree.heading(column, text= column, anchor=W)

# добавляем данные
for well in Agregator.tk_data:
    tree.insert("", END, values=well)

root.mainloop()