# sony-sync

App para Omarchy (Linux) que baixa fotos (JPEG e RAW) da Sony a6400 por Wi-Fi.

## Instalar ou atualizar

```bash
git clone https://github.com/mieeel/sony-sync.git
```

```bash
bash sony-sync/install.sh
```

## Parear (uma vez, com cabo USB)

Na câmera: MENU → Configuração → Conexão USB → Armazenam. massa. Conecte o cabo na porta Multi/Micro USB e, no app, abra a engrenagem → **Parear**.

## Usar

Com a câmera no mesmo Wi-Fi do computador, abra o Sony Sync e escolha na câmera MENU → Rede → **Enviar p/ computador**.

O pareamento usa o `sony-guid-setter` de [falk0069/sony-pm-alt](https://github.com/falk0069/sony-pm-alt).
