# Fontes dos resumos de exemplo

Os dez resumos vêm de artigos que uso na pesquisa: cinco de saúde mental com dados de dispositivos vestíveis (projeto de bolsa) e cinco de identificação e controle de robôs (TCC). Todos são revisados por pares e têm licença aberta, conferida em 2026-12-17 nos metadados do Crossref e, no caso do JMIR, no Europe PMC.

O texto de cada `.txt` é o resumo original, em inglês, sem alterações. A única exceção é `robotics/attention_lstm_manipulator_dynamics.txt`, em que a quebra de linha depois de cada título de seção (Introduction, Methods, Results, Discussion) foi restaurada, porque o texto exportado juntava o título à primeira palavra.

## Saúde mental (`mental_health/`)

| Arquivo | Artigo | Periódico | DOI | Licença |
|---|---|---|---|---|
| `wellbeing_monitoring_system_smartwatch.txt` | Machado-Jaimes, L.-G. et al. *Development of an Intelligent System for the Monitoring and Diagnosis of the Well-Being* (2022) | Sensors | [10.3390/s22249719](https://doi.org/10.3390/s22249719) | CC BY 4.0 |
| `mood_symptoms_wearables_deep_learning.txt` | Corponi, F. et al. *Automated mood disorder symptoms monitoring from multivariate time-series sensory data: getting the full picture beyond a single number* (2024) | Translational Psychiatry | [10.1038/s41398-024-02876-1](https://doi.org/10.1038/s41398-024-02876-1) | CC BY 4.0 |
| `depression_severity_wearables.txt` | Hehlmann, M. I. et al. *Using wearable data to detect depression severity across clinical and non-clinical samples* (2026) | Scientific Reports | [10.1038/s41598-026-47177-3](https://doi.org/10.1038/s41598-026-47177-3) | CC BY 4.0 |
| `digital_phenotyping_uk_population.txt` | Zhang, Y. et al. *Large-scale digital phenotyping: Identifying depression and anxiety indicators in a general UK population with over 10,000 participants* (2025) | Journal of Affective Disorders | [10.1016/j.jad.2025.01.124](https://doi.org/10.1016/j.jad.2025.01.124) | CC BY 4.0 |
| `radar_base_remote_monitoring.txt` | Rashid, Z. et al. *Digital Phenotyping of Mental and Physical Conditions: Remote Monitoring of Patients Through RADAR-Base Platform* (2024) | JMIR Mental Health | [10.2196/51259](https://doi.org/10.2196/51259) | CC BY 4.0 |

## Robótica (`robotics/`)

| Arquivo | Artigo | Periódico | DOI | Licença |
|---|---|---|---|---|
| `robot_model_identification_review.txt` | Lee, T. et al. *Robot Model Identification and Learning: A Modern Perspective* (2024) | Annual Review of Control, Robotics, and Autonomous Systems | [10.1146/annurev-control-061523-102310](https://doi.org/10.1146/annurev-control-061523-102310) | CC BY 4.0 |
| `deep_networks_system_identification_survey.txt` | Pillonetto, G. et al. *Deep networks for system identification: A survey* (2025) | Automatica | [10.1016/j.automatica.2024.111907](https://doi.org/10.1016/j.automatica.2024.111907) | CC BY 4.0 |
| `lstm_autoencoder_robot_trajectories.txt` | Krejčí, J. et al. *Learning and Reconstruction of Mobile Robot Trajectories with LSTM Autoencoders: A Data-Driven Framework for Real-World Deployment* (2025) | AI | [10.3390/ai6120302](https://doi.org/10.3390/ai6120302) | CC BY 4.0 |
| `attention_lstm_manipulator_dynamics.txt` | Huang, W. et al. *Velocity-aware spatial-temporal attention LSTM model for inverse dynamic model learning of manipulators* (2024) | Frontiers in Neurorobotics | [10.3389/fnbot.2024.1353879](https://doi.org/10.3389/fnbot.2024.1353879) | CC BY 4.0 |
| `gaussian_process_mpc_path_following.txt` | Wang, J. et al. *Learning-based model predictive control for improved mobile robot path following using Gaussian processes and feedback linearization* (2023) | Journal of Field Robotics | [10.1002/rob.22165](https://doi.org/10.1002/rob.22165) | CC BY-NC-ND 4.0 |

## O que cada exemplo testa

| Arquivo | Tipo esperado | Por que está aqui |
|---|---|---|
| `wellbeing_monitoring_system_smartwatch.txt` | `proposta_de_metodo` | Sistema completo (site, API, modelos) com uma comparação de algoritmos no fim |
| `mood_symptoms_wearables_deep_learning.txt` | `proposta_de_metodo` | Caso de fronteira: propõe uma tarefa e um pipeline, mas também é um estudo com pacientes |
| `depression_severity_wearables.txt` | `empirico` | Números de amostra e de desempenho que precisam ser preservados |
| `digital_phenotyping_uk_population.txt` | `empirico` | Único resumo com uma seção de limitações explícita |
| `radar_base_remote_monitoring.txt` | `proposta_de_metodo` | Plataforma de software, sem métrica de resultado |
| `robot_model_identification_review.txt` | `revisao` | Revisão sem dados próprios; "Dados" deve sair "não informado" |
| `deep_networks_system_identification_survey.txt` | `revisao` | Revisão longa e técnica (296 palavras) |
| `lstm_autoencoder_robot_trajectories.txt` | `proposta_de_metodo` | Declara o limite da validação (ambiente interno, modo offline) sem usar a palavra "limitação" |
| `attention_lstm_manipulator_dynamics.txt` | `proposta_de_metodo` | Resumo estruturado em seções e com várias porcentagens |
| `gaussian_process_mpc_path_following.txt` | `proposta_de_metodo` | Método do tema do TCC (processos gaussianos) testado em campo |
