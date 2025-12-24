# Especificación Clínica v1 - App de Evaluación GMA

## 1. Definición del Alcance

### 1.1 Objetivo General
Desarrollar una herramienta de **apoyo al tamizaje** para la estimación de riesgo de parálisis cerebral en lactantes, basada en el análisis automático de videos mediante visión por computación, inspirada en la evaluación de Movimientos Generales (GMA) de Prechtl.

### 1.2 Población Objetivo
- **Rango de Edad:** Recién nacidos a 3 meses de edad corregida (fase de "Writhing Movements" a inicio de "Fidgety Movements").
- **Inclusión:**
  - Recién nacidos de término.
  - Recién nacidos prematuros (utilizando edad corregida).
- **Exclusión:** Lactantes mayores de 5 meses (post-término), donde la GMA pierde valor predictivo primario para PC.

### 1.3 Tipo de Salida del Modelo (Versión 1)
Para la primera versión (MVP), se opta por un enfoque de **tamizaje priorizado**:

*   **Métrica Principal:** Nivel de Riesgo / Alerta.
    *   *Bajo Riesgo:* Patrones de movimiento dentro de rangos esperados.
    *   *Riesgo Medio/Alerta:* Desviaciones detectadas que requieren revisión.
    *   *Alto Riesgo:* Ausencia significativa de complejidad/variabilidad o presencia de patrones anormales (ej. cramped-synchronized).
*   **Métricas Objetivas de Soporte:**
    *   Índice de Variabilidad de Movimiento.
    *   Índice de Simetría.
    *   Complejidad Temporal.
*   **Visualización:** Gráficos de evolución temporal de las métricas durante el video.

### 1.4 Rol de la Aplicación
**IMPORTANTE:** Esta aplicación es una **herramienta de apoyo y triaje**.
- **NO** realiza diagnósticos médicos.
- **NO** reemplaza la evaluación clínica presencial.
- Su función es filtrar y priorizar casos para que los especialistas (kinesiólogos, neurólogos infantiles) enfoquen su atención en los videos con mayores indicadores de riesgo.

## 2. Consideraciones Éticas y de Seguridad
- Los videos deben ser tratados como Datos Sensibles de Salud.
- El consentimiento informado es obligatorio para la carga de videos.
- La decisión final siempre recae en el profesional humano.
