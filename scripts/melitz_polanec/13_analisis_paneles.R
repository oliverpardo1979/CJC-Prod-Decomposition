# Análisis complementarios con los paneles de empresas de la EAM, la EAC y la EAS (secciones 2, 3, 5 y 7 del boletín).
#
# 1. Productividad por tamaño (2024, pesos corrientes): valor agregado por trabajador según rango de personal.
# 2. Dispersión: brecha entre los percentiles 90 y 10 de phi = log(VA real / trabajador), por año. En la EAM también dentro de la clase CIIU de 4 dígitos.
# 3. Tipo de reasignación: entre las sobrevivientes de cada ventana, cambio del empleo según el cuartil de productividad inicial.
#    Si el empleo de las más productivas sube, la reasignación es "expansiva"; si sobre todo cae el de las menos productivas, es "defensiva".
# 4. Concentración (solo EAM, que trae CIIU): participación de las 4 empresas más grandes en el valor agregado de su clase de 4 dígitos,
#    promedio ponderado por el valor agregado de cada clase.
# Mismas ventanas y muestra que 04 y 08 (muestra == TRUE). Los paneles locales no se versionan.
# Entradas: data/melitz_polanec/panel_empresas_{EAM,EAC,EAS}.rds
# Salidas : data/melitz_polanec/tables/paneles_*.csv
# Uso     : Rscript scripts/melitz_polanec/13_analisis_paneles.R   (desde la raíz del repositorio)

source("scripts/melitz_polanec/_paths.R")
suppressMessages(library(dplyr))
out <- project_path("data", "melitz_polanec", "tables")
leer <- function(e) readRDS(project_path("data", "melitz_polanec", paste0("panel_empresas_", e, ".rds"))) %>% filter(muestra)
P <- list(EAM = leer("EAM") %>% rename(id = emp), EAC = leer("EAC"), EAS = leer("EAS"))
ventanas <- list(EAM = list(c(2010, 2015), c(2015, 2019), c(2019, 2024)), EAC = list(c(2015, 2019), c(2020, 2024)),
                 EAS = list(c(2010, 2015), c(2015, 2019), c(2019, 2024)))
q <- function(x, w, p) { o <- order(x); x <- x[o]; w <- w[o]; x[which(cumsum(w) / sum(w) >= p)[1]] }

# ---- 1. Productividad por tamaño, 2024 ------------------------------------------------------------------------
cortes <- c(-Inf, 9, 50, 200, Inf); etiquetas <- c("Menos de 10", "10 a 50", "51 a 200", "Más de 200")
tam <- bind_rows(lapply(names(P), function(e) P[[e]] %>% filter(anio == 2024) %>%
  mutate(rango = cut(l, cortes, etiquetas)) %>% group_by(rango) %>%
  summarise(encuesta = e, empresas = n(), personal = sum(l), va_millones_por_trabajador = sum(va) / sum(l) / 1e3,
            mediana_millones = median(va / l) / 1e3, .groups = "drop")))
write.csv(tam, file.path(out, "paneles_productividad_tamano_2024.csv"), row.names = FALSE)
print(tam, n = 40)

# ---- 2. Dispersión ----------------------------------------------------------------------------------------------
disp <- bind_rows(lapply(names(P), function(e) P[[e]] %>% group_by(anio) %>%
  summarise(encuesta = e, empresas = n(), p90_p10 = unname(quantile(phi, .9) - quantile(phi, .1)),
            p75_p25 = unname(quantile(phi, .75) - quantile(phi, .25)), .groups = "drop")))
disp_eam <- P$EAM %>% group_by(anio, ciiu_principal) %>% filter(n() >= 5) %>% mutate(phi_c = phi - mean(phi)) %>% ungroup() %>%
  group_by(anio) %>% summarise(p90_p10_dentro_ciiu4 = unname(quantile(phi_c, .9) - quantile(phi_c, .1)), .groups = "drop")
disp <- disp %>% left_join(disp_eam %>% mutate(encuesta = "EAM"), by = c("anio", "encuesta"))
write.csv(disp, file.path(out, "paneles_dispersion.csv"), row.names = FALSE)
print(disp %>% filter(anio %in% c(2005, 2010, 2015, 2019, 2024)) %>% mutate(across(where(is.numeric), ~ round(.x, 2))))

# ---- 3. Tipo de reasignación ------------------------------------------------------------------------------------------
reas <- list()
for (e in names(P)) for (v in ventanas[[e]]) {
  a <- P[[e]] %>% filter(anio == v[1]) %>% select(id, phi1 = phi, l1 = l)
  b <- P[[e]] %>% filter(anio == v[2]) %>% select(id, l2 = l)
  s <- inner_join(a, b, by = "id") %>% mutate(cuartil = ntile(phi1, 4))
  L1 <- sum(s$l1); L2 <- sum(s$l2)
  reas[[paste(e, v[1])]] <- s %>% group_by(cuartil) %>%
    summarise(encuesta = e, ventana = paste0(v[1], "-", v[2]), empresas = n(), empleo_inicial = sum(l1), empleo_final = sum(l2),
              pct_empresas_crecen = 100 * mean(l2 > l1), .groups = "drop") %>%
    mutate(cambio_empleo_pct = 100 * (empleo_final / empleo_inicial - 1), part_inicial = 100 * empleo_inicial / L1,
           part_final = 100 * empleo_final / L2, cambio_part_pp = part_final - part_inicial,
           cambio_empleo_total_sobrev_pct = 100 * (L2 / L1 - 1))
}
reas <- bind_rows(reas)
write.csv(reas, file.path(out, "paneles_tipo_reasignacion.csv"), row.names = FALSE)
print(reas %>% select(encuesta, ventana, cuartil, empresas, cambio_empleo_pct, cambio_part_pp, pct_empresas_crecen, cambio_empleo_total_sobrev_pct) %>%
        mutate(across(where(is.numeric), ~ round(.x, 1))), n = 40)

# ---- 4. Concentración en la industria (EAM) --------------------------------------------------------------------------
conc <- P$EAM %>% filter(anio %in% c(2005, 2010, 2015, 2019, 2024)) %>% group_by(anio, ciiu_principal) %>%
  arrange(desc(va), .by_group = TRUE) %>%
  summarise(empresas = n(), va_clase = sum(va), cr4 = sum(head(va, 4)) / sum(va), .groups = "drop") %>%
  filter(empresas >= 4) %>% group_by(anio) %>%
  summarise(clases = n(), cr4_ponderado = 100 * weighted.mean(cr4, va_clase), cr4_mediana = 100 * median(cr4),
            pct_va_en_clases_cr4_mayor_50 = 100 * sum(va_clase[cr4 > .5]) / sum(va_clase), .groups = "drop")
write.csv(conc, file.path(out, "paneles_concentracion_EAM.csv"), row.names = FALSE)
print(conc %>% mutate(across(where(is.numeric), ~ round(.x, 1))))
