import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


def preparar_datos(ruta_csv: str) -> pd.DataFrame:
    df = pd.read_csv(ruta_csv)
    df["latencia_ms"] = df["latencia_ms"].fillna(df["latencia_ms"].mean())
    df["perdida_paquetes"] = df["perdida_paquetes"].fillna(
        df["perdida_paquetes"].mean()
    )
    return df


def entrenar_modelo(df: pd.DataFrame, ruta_modelo: str) -> None:
    columnas_entrada = ["latencia_ms", "perdida_paquetes", "uso_cpu"]
    X = df[columnas_entrada]
    y = df["estado_critico"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    modelo = LogisticRegression()
    modelo.fit(X_train, y_train)

    predicciones = modelo.predict(X_test)
    precision = accuracy_score(y_test, predicciones)
    print(f"Precisión del modelo en prueba: {precision * 100:.1f}%")

    joblib.dump(modelo, ruta_modelo)
    print(f"Modelo guardado en: {ruta_modelo}")


def probar_inferencia(ruta_modelo: str) -> None:
    modelo_cargado = joblib.load(ruta_modelo)

    nuevos_enlaces = pd.DataFrame(
        [
            {"latencia_ms": 16, "perdida_paquetes": 0.0, "uso_cpu": 27},
            {"latencia_ms": 102, "perdida_paquetes": 5.5, "uso_cpu": 91},
        ]
    )

    resultados = modelo_cargado.predict(nuevos_enlaces)
    for indice, pred in enumerate(resultados):
        etiqueta = "CRÍTICO" if pred == 1 else "NORMAL"
        print(f"Enlace {indice + 1} Predicción: {etiqueta}")


if __name__ == "__main__":
    datos_limpios = preparar_datos("enlaces_red.csv")
    entrenar_modelo(datos_limpios, "modelo_enlaces.joblib")
    probar_inferencia("modelo_enlaces.joblib")
