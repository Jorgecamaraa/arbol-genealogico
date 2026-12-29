# Metodología Genealógica y Estándar de Prueba

Este proyecto adopta un estándar riguroso de prueba genealógica (inspirado en el *Genealogical Proof Standard*) adaptado a los fondos documentales de **Yucatán**, **Cuba**, **Veracruz/CDMX**, **Béarn (Francia)** y la historiografía nobiliaria medieval europea.

## 1. Escala de confianza y clasificación de fuentes
- **`confirmed`**: Respaldado por acta primaria (registro civil, partida sacramental), esquela/nota periodística contemporánea directa (ej. *Diario de Yucatán*, *Reforma*) o concordancia de fuentes académicas primarias sin contradicción.
- **`probable`**: Inferencia sólida por convergencia de índices genealógicos (*FamilySearch*, *Geneanet*, *Sanchiz IIH-UNAM*), clúster de hermanos o cronología consistente, pendiente de inspección del acta original.
- **`hypothesis`**: Línea abierta o puente aún no demostrado documentalmente (ej. entronque s. XVIII–XIX entre `José Domingo Cámara Sosa` y el tronco colonial Cámara, o línea materna abierta por privacidad civil post-1930/1950).

### Tipología de fuentes (`sources[].type`)
1. `primary`: Actas de nacimiento, matrimonio o defunción (Registro Civil, libros sacramentales, *Archives Départementales*).
2. `obituary`: Esquelas y notas luctuosas en prensa (*Diario de Yucatán*, *Por Esto!*, *Reforma*, *El Dictamen*).
3. `press`: Notas sociales, profesionales o gubernamentales verificables (*Diario Oficial*, directorios, prensa).
4. `genealogy_db`: Bases indexadas con respaldo de actas o citas (*FamilySearch*, *Seminario de Genealogía Mexicana* de Javier Sanchiz IIH-UNAM, *Geneanet* con fuentes, *Emigration64*, *WikiTree*).
5. `academic_book`: Obras historiográficas, diccionarios biográficos y estudios académicos arbitrados.

## 2. Registro Civil y Parroquias de Yucatán (siglos XVI–XX)
- **Siglos XIX–XX (Registro Civil):** Tras la secularización de 1859, el Registro Civil de Yucatán (Mérida, Tekax, Cuzamá, Homún, Progreso, Motul, Tihosuco) conserva actas con nombres de padres y abuelos. Sin embargo, las actas posteriores a ~1930–1950 están sujetas a **restricciones de privacidad legal** en fuentes públicas abiertas; por ello la conexión exacta de ciertos nodos recientes se documenta con esquelas o se deja en espera de acta solicitada por el interesado.
- **Siglos XVI–XIX (Parroquias):** El Sagrario Metropolitano de Mérida (bautismos, matrimonios y defunciones desde el s. XVI), junto con parroquias del interior (Tihosuco, Conkal, Hocabá, Tekax), permite reconstruir cadenas continuas mediante *FamilySearch* (microfilmes del Archivo Histórico del Arzobispado de Yucatán).
- **Historiografía yucateca de referencia:**
  - **José María Valdés Acosta**, *A través de las centurias* (Mérida, 1923–1931): obra fundamental para linajes peninsulares (*Cámara*, *Montejo*, *Arellano*, *Sandoval*, *Solís*, *Osorio*), siempre cotejada contra actas parroquiales para evitar errores de homonimia.
  - **Ignacio de Arrigunaga Peón** y **Joaquín de Arrigunaga Peón**: estudios sobre familias fundadoras y encomenderas de Yucatán (*Cámara*, *Bolio*, *Peón*).
  - **Jorge Ignacio Rubio Mañé**: documentación archivística virreinal (AGN / Archivo General de Indias) sobre conquistadores y pobladores de Yucatán.

### Regla anti-homonimia en Yucatán
En Yucatán es frecuente la repetición de combinaciones de nombre y apellido entre primos o generaciones cercanas (ej. *Juan de la Cámara* padre e hijo; *Matías José Cámara Solís* vs. *José Domingo Cámara Sosa*). Toda fusión o enlace exige verificar:
1. Coincidencia de cónyuge e hijos conocidos.
2. Coherencia cronológica (edad fértil parental entre 15 y 55 años en mujeres, 15 y 75 en hombres).
3. Localidad parroquial concordante.

## 3. Archivos Cubanos (Remedios / La Habana, siglos XVIII–XX)
La rama **Menéndez** enlaza Yucatán con Cuba y Asturias:
- **San Juan de los Remedios y La Habana:** Las partidas sacramentales de bautismo y matrimonio (siglos XVIII–XIX) en el Obispado de Santa Clara / Arquidiócesis de La Habana documentan el paso desde **Gijón (Asturias)** hacia Cuba y la posterior migración a Mérida, Yucatán (ej. **Carlos R. Menéndez González** y su entorno familiar).
- Se utilizan índices parroquiales cubanos, registros migratorios del puerto de Progreso/La Habana y la biografía documentada de *Carlos R. Menéndez* (*Diario de Yucatán*, hemeroteca histórica).

## 4. Registros Departamentales de Béarn, Francia (AD64)
La rama **Porte-Petit** procede del suroeste de Francia (*Pyrénées-Atlantiques*, antiguo Béarn):
- **Archives Départementales des Pyrénées-Atlantiques (AD64, Pau):** Conservan en línea los registros de *État Civil* (1792–1910+) y *Registres paroissiaux* (Ancien Régime) de **Cardesse**, **Sainte-Marie d'Oloron** y **Moumour**.
- **Particularidad onomástica bearnesa (`nom de maison`):** Las partículas *dit* / *ditte* (ej. `Laborde dit Porte`, `Guirault ditte de Petit`, `Porte dit Petit`) designan la casa rural (*ostau*) de residencia y no un cambio secreto de identidad ni origen extranjero.
- **Emigración a México:** Se contrasta con las bases de *Emigration64* (listas de pasaportes del puerto de Burdeos y cartas consulares en Minatitlán/Veracruz) y *Sanchiz (IIH-UNAM)* para Córdoba, Orizaba y Veracruz.

## 5. Genealogía Nobiliaria y Real Medieval (siglos VI–XVI)
A partir de los enlaces documentados en Yucatán (**Francisco de Montejo el Adelantado**, **Íñigo de Arellano y Mendoza**, **Catalina Hurtado de Mendoza y Luna**), la línea asciende hacia la alta nobleza castellana y las casas reales ibéricas y europeas:
- **Fuentes de autoridad:**
  - **Real Academia de la Historia (RAH)** — *Diccionario Biográfico Español* y Colección **Salazar y Castro** (tablas genealógicas de Mendoza, Arellano, Luna, Suárez de Figueroa, Enríquez).
  - *Crónicas reales* y cartularios medievales validados por historiografía crítica moderna (ej. *Foundation for Medieval Genealogy — MedLands* de Charles Cawley, *Europäische Stammtafeln*).
- **Criterio de honestidad:** Aunque los eslabones internos medievales (s. XVI → s. VI, hasta **Carlomagno** y **San Arnulfo de Metz**) cuentan con amplio consenso historiográfico, la conexión de todo este bloque con el probando **Jorge Eduardo Cámara Porte Petit** depende del **puente parroquial pendiente (s. XVIII–XIX)** entre `José Domingo Cámara Sosa` (Gen 6) y el tronco colonial `Cámara Solís / Cámara Osorio` (Gen 9–10). Por ello, la relación completa se marca explícitamente como condicional a dicho puente.
