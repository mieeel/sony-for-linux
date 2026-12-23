# Sony Sync

App desktop para **Omarchy (Arch Linux)** que baixa fotos de uma **Sony a6400** por Wi-Fi. O programa oficial da Sony não existe para Linux.

Usuário: prefere explicações breves e diretas, em português. Quer app com interface, instalação simples e nada de terminal no uso diário.

## Arquivos

- `sony-sync`: o app inteiro (Python, GTK4 + libadwaita, biblioteca `gphoto2`).
- `install.sh`: instala dependências e copia o app. O usuário atualiza com `git pull` e roda o instalador de novo.
- `README.md`: instruções para o usuário.

## Como funciona

1. **Pareamento (uma vez, USB):** compila o `sony-guid-setter` de [falk0069/sony-pm-alt](https://github.com/falk0069/sony-pm-alt) (commit fixo) e roda com `pkexec`. Câmera em modo Armazenam. massa, porta Multi/Micro USB.
2. **Detecção:** na câmera, MENU → Rede → Enviar p/ computador. O app ouve o anúncio SSDP na porta UDP 1900 (o instalador libera no `ufw`).
3. **Transferência:** PTP/IP com o GUID do pareamento, numa única conexão.

Instalação: venv em `~/.local/share/sony-sync/venv` (com `--system-site-packages`), app em `~/.local/bin/sony-sync`, fotos em `~/Pictures/Sony/AAAA-MM-DD/`.

## Funções

- Modos: Escolher (miniaturas por dia), Só de hoje, Todas.
- JPG e RAW (`.ARW`) da mesma foto ficam juntos; marca as já baixadas.
- Barra de progresso; se a conexão cair durante o download, retoma no próximo envio.

## Estado

**Confirmado na câmera real:** pareamento, download por Wi-Fi e escolha de fotos.

**Falta confirmar na versão com o visual novo:** miniaturas sem defeito, rotação das fotos em pé e progresso dentro de cada arquivo.

## Cuidados

- `get_data_and_size()` não mantém o `CameraFile` vivo: copie os bytes com o objeto ainda referenciado (senão as miniaturas corrompem).
- `gphoto2 --get-all-files` baixa o cartão inteiro; a seleção feita na câmera não é considerada.
- Os testes usaram uma câmera falsa (Xvfb + objeto que imita `gp.Camera`); não há testes salvos no projeto.
