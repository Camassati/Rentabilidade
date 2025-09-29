def calcular_mob_max(pd):
    df = pd.copy() 
    inicio = 202509  # Setembro/2025

    # --- converter ano_mes para datetime ---
    df["ano_mes"] = pd.to_datetime(df["ano_mes"].astype(str), format="%Y%m")

    # --- extrair colunas ---
    df["ano"] = df["ano_mes"].dt.year
    df["mes"] = df["ano_mes"].dt.month
    df["semestre"] = (df["mes"] - 1) // 6 + 1
    df["trimestre"] = (df["mes"] - 1) // 3 + 1

    # --- calcular contagem de meses a partir da data de início ---
    inicio_dt = pd.to_datetime(str(inicio), format="%Y%m")
    df["mes_contagem"] = ((inicio_dt.year - df["ano_mes"].dt.year) * 12 +
                        (inicio_dt.month - df["ano_mes"].dt.month))

    return df