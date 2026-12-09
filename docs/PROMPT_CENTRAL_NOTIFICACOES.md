# Central de Notificações - Prompt Explicativo

## Visão Geral
A Central de Notificações (`/central-notificacoes`) é uma interface administrativa para configurar, gerenciar e auditar alertas operacionais do SRA. Restrita a coordenadores e administradores.

## Funcionalidades Principais

### Gestão de Alertas
- **Criar alertas**: Modal wizard de 6 etapas (Geral → Frequência → Evento → Alerta → Fluxo → Revisão)
- **Editar alertas**: Modificar configurações de alertas existentes
- **Duplicar alertas**: Criar cópia de alerta existente
- **Ativar/Pausar/Encerrar**: Controle de ciclo de vida dos alertas
- **Filtros**: Busca por nome, status (rascunho, agendado, ativo, pausado, encerrado) e frequência (único, recorrente)

### Tipos de Alerta
- **Alertas Recorrentes**: Configurados com ciclo de recorrência (diária, semanal, mensal, etc.)
- **Alertas Únicos**: Disparo único em data/hora específica

### Fluxo de Mensagens
- **Tipos de mensagem**: Abertura, Lembrete, Última Chamada, DEFCON 4, Customizado
- **Destinatários por perfil**: Autor, Coordenador, Administrador
- **Posição no ciclo**: Dia e hora de disparo dentro do ciclo de recorrência
- **Tabela de fluxo**: Visualização de mensagens configuradas com ordem, tipo, dia, hora e status

### DEFCON
- **Ativar DEFCON**: Modo de emergência para notificações críticas
- **Desativar DEFCON**: Retorno ao modo normal de operação

### Validação de Seções
- **Modal de validação**: Revisar seções enviadas por autores
- **Validar**: Aprovar seções (status → validado)
- **Reprovar**: Rejeitar seções com comentário obrigatório (status → corrigir)
- **Retentativa de notificação**: Reenviar notificações falhadas

## Endpoints (API)

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/central-notificacoes` | Página principal da central |
| POST | `/central-notificacoes/parametros-ciclo` | Salvar parâmetros do ciclo mensal |
| POST | `/central-notificacoes/defcon-ativar` | Ativar modo DEFCON |
| POST | `/central-notificacoes/defcon-desativar` | Desativar modo DEFCON |
| POST | `/central-notificacoes/enviar-email` | Enviar email manualmente |
| POST | `/central-notificacoes/testar/abrir-periodo` | Testar abertura de período |
| POST | `/central-notificacoes/testar/notificar` | Testar envio de notificação |
| POST | `/central-notificacoes/testar/retry` | Retentar notificações falhadas |

## Modelos de Dados

### Alerta (Alertas Recorrentes)
- `nome`: Nome do alerta
- `descricao`: Descrição opcional
- `frequencia`: Tipo de recorrência (único, recorrente)
- `subtipo_recorrencia`: Detalhe da recorrência (diária, mensal, etc.)
- `timezone`: Fuso horário
- `inicio_ciclo_evento_posicao`: Posição de início do evento no ciclo
- `fim_ciclo_evento_posicao`: Posição de término do evento no ciclo
- `inicio_ciclo_alerta_posicao`: Posição de início do alerta no ciclo
- `fim_ciclo_alerta_posicao`: Posição de término do alerta no ciclo
- `condicao_encerramento`: Condição para encerrar o alerta
- `status`: rascunho, agendado, ativo, pausado, encerrado
- `fluxos`: Lista de mensagens (AlertaFluxo)

### AlertaUnico (Alertas Únicos)
- Data/hora específica para disparo único

### AlertaFluxo (Mensagens do Fluxo)
- `ordem`: Ordem de execução
- `tipo_mensagem`: Tipo (abertura, lembrete, etc.)
- `dia_no_ciclo`: Dia no ciclo de disparo
- `hora_disparo`: Hora do disparo
- `ativo`: Status de ativação

### DefconConfig
- `ativo`: Status de ativação
- `nivel`: Nível DEFCON
- `ativado_em`: Data/hora de ativação
- `ativado_por`: ID do usuário que ativou

## Tabelas de Visualização

### Tabela de Alertas Recorrentes
- Colunas: Nome, Descrição, Frequência, Timezone, Posição Evento, Posição Alerta, Condição Encerramento, Fluxo, Ações
- Badge de status colorido
- Detalhes expandíveis do fluxo

### Tabela de Fluxo
- Colunas: Ordem, Tipo, Dia, Hora, Status
- Indicadores visuais de ativo/inativo

### Tabela de Logs e Auditoria
- Colunas: Data, Evento, Descrição, Usuário
- Histórico de ações no sistema
