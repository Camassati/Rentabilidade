import pandas as pd
import numpy as np

safra_vals = [201901, 201902]
segmento = ["Itau Agencias", "Itau Uniclass","Personnalite"]
Tipo_cliente = ["Abertura","legado"]
MOB_vals = [1, 2, 3, 9, 12, 20, 32, 40, 52, 60, 72]
PORTIFOLIO_vals = [0,1,2,3,4,5,6]    # 0..6
POLARIS_vals = ["A_B", "C_D", "E1_E3", "E+"]
SEIS_BANCOS_vals = ["a. agro", "b. alta_renda", "c. func_pub", "d. media_renda", "e. massificado", "f. renuncia", "z. else"]

PATH_BASE = "base_total.xlsx" 

def carregar_base(path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name=0)
    df = df.rename(columns={
        "TIPO CLI": "TIPO CLIENTE",
        "Safra": "SAFRA",
        "mob_max": "MOB_MAX"
    })

    # Garantias mínimas de colunas
    for col in ["SEGMENTO","TIPO CLIENTE","Mob","PORTIFÓLIO","POLARIS","6 BANCOS","SAFRA","MOB_MOB","MOB_MAX","COMP","FLAG_ATIVO",
                "PB","MFB","MFA","MFCEA","TAR","CC","CUSTO","CEA","QTD","VC"]:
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


df_base = carregar_base(PATH_BASE)

# ====== FILTRO GLOBAL ======
filtro = (
    df_base["safra"].isin(safra_vals) & 
    df_base["segmento"].isin(segmento) & 
    df_base["tipo_cliente"].isin(Tipo_cliente)  & 
    df_base["mob"].isin(MOB_vals) & 
    df_base["portfolio"].isin(PORTIFOLIO_vals) &
    df_base["polaris"].isin(POLARIS_vals) &
    df_base["seis_bancos"].isin(SEIS_BANCOS_vals) 
)
df_filtrado = df_base.loc[filtro].copy()

# ====== REGRAS FIXAS ======
# QTD: soma apenas se COMP == 0 ou NaN
df_filtrado["QTD_VALIDO"] = np.where(
    (df_filtrado["COMP"].isna()) | (df_filtrado["COMP"] == 0),
    df_filtrado["QTD"], 
    0
)

# QTD_ATIVA (regra nova): COMP == 0 e VC > 0
df_filtrado["QTD_ATIVA"] = np.where(
    (df_filtrado["COMP"] == 0) & (df_filtrado["VC"] > 0),
    df_filtrado["QTD"], 
    0
)

# ====== RAROC POR LINHA ======
# RAROC_i = ( ((PB - CC - CUSTO - (PB*0.0465 + TAR*0.05)) * 0.55) * 12 / CEA ) + 0.019
# Proteção contra divisão por zero/NaN em CEA
num = (df_filtrado["PB"] - df_filtrado["CC"] - df_filtrado["CUSTO"] - (df_filtrado["PB"]*0.0465 + df_filtrado["TAR"]*0.05))
num = num * 0.55 * 12
den = df_filtrado["CEA"]

df_filtrado["RAROC"] = np.where(
    (den.notna()) & (den != 0),
    (num / den) + 0.019,
    np.nan
)

# ====== AGREGAÇÃO ======
# Somar medidas e tirar média do RAROC (calculado por linha)
agg_dict = {
    "PB":"sum","MFB":"sum","MFA":"sum","MFCEA":"sum","TAR":"sum","CC":"sum","CUSTO":"sum","CEA":"sum","VC":"sum",
    "QTD_VALIDO":"sum","QTD_ATIVA":"sum","RAROC":"mean"
}

df_sum = (
    df_filtrado
    .groupby(
        ["safra","segmento","tipo_cliente","mob","portfolio","polaris","seis_bancos"],
        as_index=False
    )
    .agg(agg_dict)
    .rename(columns={"QTD_VALIDO": "QTD"})
)

# ====== ORGANIZA COLUNAS ======
colunas_dim = ["safra","segmento","tipo_cliente","mob","portfolio","polaris","seis_bancos"]
colunas_met = ["PB","MFB","MFA","MFCEA","TAR","CC","CUSTO","CEA","VC","QTD","QTD_ATIVA","RAROC"]
df_sum = df_sum[colunas_dim + colunas_met]

# ====== EXPORTA ======
df_sum.to_excel("output/completa.xlsx", index=False)
