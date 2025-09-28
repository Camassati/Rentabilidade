import pandas as pd
import sqlite3 as sql 


safra_vals = [201901, 201902, 201903, 201904, 201905, 201906, 201907, 201908, 201909, 201910, 201911, 201912]
segmento = ["Itau Agencias", "Itau Uniclass","Personnalite"]
Tipo_cliente = ["Abertura","Legado"]
MOB_vals = [1, 2, 3, 9, 12, 20, 32, 40, 52, 60, 72]
PORTIFOLIO_vals = [0,1,2,3,4,5,6]    # 0..6
POLARIS_vals = ["A_B", "C_D", "E1_E3", "E+"]
SEIS_BANCOS_vals = ["agro", "alta_renda", "func_pub", "media_renda", "massificado", "renuncia", "else"]

PATH_BASE = "EXPOST.xlsx" 

def carregar_base(path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name=0)
    df = df.rename(columns={
        "TIPO CLI": "TIPO CLIENTE",
        "Safra": "SAFRA",
        "mob_max": "MOB_MAX"
    })
    # Garantias mínimas de colunas
    for col in ["SEGMENTO","TIPO CLIENTE","Mob","PORTIFÓLIO","POLARIS","6 BANCOS","SAFRA","MOB_MOB","MOB_MAX"]:
        if col not in df.columns:
            df[col] = pd.NA

    # SAFRA, ANO, MÊS + rótulos
    df["SAFRA"]   = pd.to_numeric(df["SAFRA"], errors="coerce").astype("Int64")
    df["ANO_NUM"] = (df["SAFRA"] // 100).astype("Int64")
    df["MES_NUM"] = (df["SAFRA"] % 100).astype("Int64")

    df["ANO_LABEL"] = df["ANO_NUM"].astype("Int64").astype("string") + "_TOTAL"
    df["SEM_LABEL"] = df.apply(lambda r: (f"{int(r.ANO_NUM)}_{1:02d}_SEM" if pd.notna(r.MES_NUM) and r.MES_NUM<=6 else
                                          f"{int(r.ANO_NUM)}_{2:02d}_SEM") if pd.notna(r.ANO_NUM) else pd.NA, axis=1)
    df["TRI_LABEL"] = df.apply(lambda r: (f"{int(r.ANO_NUM)}_{((int(r.MES_NUM)-1)//3+1):02d}_TRI")
                               if pd.notna(r.ANO_NUM) and pd.notna(r.MES_NUM) else pd.NA, axis=1)
    return df
"""MY_TABLE = "sqlite_master"""
"""conn = sql.connect("base_rentabilidade.sqlite")
tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table';", conn)
if MY_TABLE not in tables["name"].values:
    df_base = pd.read_sql("SELECT * FROM fact_movimentos ", conn)
    df_base.to_excel("EXPOST.xlsx", index=False)
else:
    print(f"Tabela {tables["name"].values} não existe no banco.")
conn.close()"""



df_base = carregar_base(PATH_BASE)
filtro = (df_base["safra"].isin(safra_vals) & 
    df_base["segmento"].isin(segmento) & 
    df_base["tipo_cliente"].isin(Tipo_cliente)  & 
    df_base["mob"].isin(MOB_vals) & 
    df_base["portfolio"].isin(PORTIFOLIO_vals) &
    df_base["polaris"].isin(POLARIS_vals) &
    df_base["seis_bancos"].isin(SEIS_BANCOS_vals) 
)
df_filtrado = df_base.loc[filtro].copy()
df_sum = (
    df_filtrado
    .groupby(
        ["safra","segmento","tipo_cliente","mob","portfolio","polaris","seis_bancos"],
        as_index=False
    )[["PB","MFB","MFA","MFCEA","TAR","CC","CUSTO","CEA"]]   # <<< lista
    .sum()
)
df_sum.to_excel("output/Resumo.xlsx", index=False)


""""

for safra in safra_vals:
    for seg in segmento:
        for tipo in Tipo_cliente:
            for mob in MOB_vals:
                for port in PORTIFOLIO_vals:
                    for polaris in POLARIS_vals:
                        for seis_bancos in SEIS_BANCOS_vals:
                            colunas = ["PB","MFB","MFA","MFCEA","TAR","CC","CUSTO","CEA"]
                            filtro = (
                                (df_base["safra"] == safra) & 
                                (df_base["segmento"] == seg) &
                                (df_base["tipo_cliente"] == tipo) &
                                (df_base["mob"] == mob) &
                                (df_base["portfolio"] == port) &
                                (df_base["polaris"] == polaris) &
                                (df_base["seis_bancos"] == seis_bancos)
                            )
                            valor = df_base.loc[filtro]
                            valor.to_excel(f".\output\{safra}-{seg}-{tipo}-{mob}-{port}-{polaris}-{seis_bancos}.xlsx", index=False)

                            print(f"{safra}, {seg}, {tipo}, {mob}, {port}, {polaris}, {seis_bancos}")
                           
"""
                                

                          
                            