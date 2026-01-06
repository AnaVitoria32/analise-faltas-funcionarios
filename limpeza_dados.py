from dateutil import parser
import pandas as pd
import re

df= pd.read_csv("Controle_faltas - Página1.csv")

print(df.head())
df.info()

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ","_")
)

print(df.columns)

df["nome_func"] = (
    df["nome_func"]
    .astype(str)
    .str.strip()
    .str.title()
    .str.replace("/", "-", regex=False)
)

print(df["nome_func"].head())

def converter_data(valor):
    if pd.isna(valor):
        return pd.NaT

    valor = str(valor).strip()

    try:
        if re.match(r"^\d{4}[-/]\d{2}[-/]\d{2}$", valor):
            return parser.parse(valor, yearfirst=True)
        else:
            return parser.parse(valor, dayfirst=True)
    except:
        return pd.NaT
    
df["data_falta"] = (
   df["data_falta"]
   .str.strip()
   .apply(converter_data)
)

print(df["data_falta"].head())

df["horas"] = (
    df["horas"]
    .astype(str)
    .str.strip()
    .replace({"nan" : None})
)

df["horas"] = pd.to_numeric(
    df["horas"],
    errors="coerce"
)

print(df["horas"].head())
print(df["horas"].dtype)

faltas_por_funcao = (
    df
    .groupby("nome_func", as_index=False)["horas"]
    .sum()
    .rename(columns={"horas": "total_horas_falta"})
    .sort_values(by="total_horas_falta", ascending=False)
)


faltas_por_funcao["ranking_faltas"] = (
    faltas_por_funcao["total_horas_falta"]
    .rank(method="dense", ascending=False)
    .astype(int)
)

faltas_por_funcao["alerta"] = faltas_por_funcao["total_horas_falta"].apply(
    lambda x: "⚠️ Alto" if x >= 20 else "OK"
)

print(faltas_por_funcao)


faltas_por_funcao.to_csv(
    "relatorio_faltas_por_funcionario.csv",
    index=False,
    encoding="utf-8-sig"
)
