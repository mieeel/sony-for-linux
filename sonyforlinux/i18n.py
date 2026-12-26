"""Translations. English text is the key; {} are placeholders."""
from .config import config

LANGUAGES = {"en": "English", "pt": "Português (Brasil)", "es": "Español"}

# English text is the key; {} are placeholders
STRINGS = {
    "pt": {
        'Still no camera?':
            'A câmera não apareceu?',
        'Camera and computer on the same Wi-Fi (guest networks often block it)':
            'Câmera e computador no mesmo Wi-Fi (redes de visitantes costumam bloquear)',
        '“Send to Computer” is running on the camera':
            '“Enviar p/ computador” está ativo na câmera',
        'The firewall allows UDP port 1900':
            'O firewall libera a porta UDP 1900',
        'Paired with another computer since? Pair again':
            'Pareou com outro computador depois? Pareie de novo',
        'Pair again':
            'Parear de novo',
        'Cancelling…':
            'Cancelando…',
        'Download cancelled':
            'Download cancelado',
        'The remaining photos will continue automatically.':
            'As fotos que faltam continuam automaticamente.',
        'Could not listen for the camera. Is Sony for Linux already open?':
            'Não foi possível procurar a câmera. O Sony for Linux já está aberto?',
        'Cannot write to the folder':
            'Não é possível gravar na pasta',
        'Choose another folder in Settings.':
            'Escolha outra pasta nos Ajustes.',
        'Not enough disk space':
            'Espaço em disco insuficiente',
        'Free some space, then choose “Send to Computer” again.':
            'Libere espaço e escolha “Enviar p/ computador” de novo.',
        'The camera refused the connection':
            'A câmera recusou a conexão',
        'Choose “Send to Computer” again. If it keeps failing, pair the camera again.':
            'Escolha “Enviar p/ computador” de novo. Se continuar falhando, pareie a câmera outra vez.',
        'Lost the connection to the camera':
            'A conexão com a câmera caiu',
        'Keep it on and near the router, then choose “Send to Computer” again.':
            'Mantenha-a ligada e perto do roteador e escolha “Enviar p/ computador” de novo.',
        'Something went wrong':
            'Algo deu errado',
        'Try again. If it keeps happening, report it with the details below.':
            'Tente de novo. Se persistir, relate o problema com os detalhes abaixo.',
        'The pairing tool is not installed. Run the installer again.':
            'A ferramenta de pareamento não está instalada. Rode o instalador de novo.',
        'The camera did not answer. Unplug it, plug it in again and retry.':
            'A câmera não respondeu. Desconecte, conecte de novo e tente outra vez.',
        'Last 7 days':
            'Últimos 7 dias',
        'Last 30 days':
            'Últimos 30 dias',
        'All time':
            'Todo o período',
        'No photos in this period':
            'Nenhuma foto neste período',
        'Reading the card… {}':
            'Lendo o cartão… {}',
        'On the camera, choose MENU → Network → Send to Computer.':
            'Na câmera, escolha MENU → Rede → Enviar p/ computador.',
        'Both on the same trusted Wi-Fi.':
            'Ambos no mesmo Wi-Fi confiável.',
        'Choose':
            'Escolher',
        'Today only':
            'Só de hoje',
        'All':
            'Todas',
        'Today':
            'Hoje',
        'Yesterday':
            'Ontem',
        'Open photo folder':
            'Abrir pasta das fotos',
        'Settings':
            'Ajustes',
        'Connection lost':
            'Conexão perdida',
        'Trying again… {} of {}':
            'Tentando de novo… {} de {}',
        'Omarchy theme':
            'Tema do Omarchy',
        'Use the colors of your desktop':
            'Usar as cores do seu sistema',
        'New only':
            'Só novas',
        'Pair once':
            'Pareie uma vez',
        'Connect the camera with a USB cable and click Pair camera.':
            'Conecte a câmera com um cabo USB e clique em Parear câmera.',
        'Same Wi-Fi':
            'Mesmo Wi-Fi',
        'Camera and computer on the same network you trust.':
            'Câmera e computador na mesma rede de confiança.',
        'Send':
            'Envie',
        'Pick':
            'Escolha',
        'Mark the photos you want, or use “New only” to get everything you do not have yet.':
            'Marque as fotos que quiser, ou use “Só novas” para receber tudo o que ainda não tem.',
        'How it works':
            'Como funciona',
        'Get started':
            'Começar',
        'Run in background':
            'Rodar em segundo plano',
        'Starts with the computer; with “New only”, no click needed':
            'Inicia com o computador; com “Só novas”, sem nenhum clique',
        'Show':
            'Mostrar',
        'Nothing new':
            'Nada novo',
        'Everything here is already on your computer.':
            'Tudo isso já está no seu computador.',
        'Language':
            'Idioma',
        'Save to':
            'Salvar em',
        'Change':
            'Alterar',
        'Pair camera':
            'Parear câmera',
        'Only once, with a USB cable':
            'Só na primeira vez, com cabo USB',
        'Pair':
            'Parear',
        'Cancel':
            'Cancelar',
        'Ready to import':
            'Pronto para importar',
        'Pair your camera first':
            'Primeiro, pareie a câmera',
        'Looking for the camera…':
            'Procurando a câmera…',
        'Drag or Shift+click to select several · Ctrl+A selects all':
            'Arraste ou use Shift+clique para marcar várias · Ctrl+A marca todas',
        'Select all':
            'Marcar todas',
        'Select day':
            'Marcar dia',
        'Download':
            'Baixar',
        'Download ({})':
            'Baixar ({})',
        'Already saved':
            'Já baixada',
        'Back':
            'Voltar',
        'Open folder':
            'Abrir pasta',
        'Camera found':
            'Câmera encontrada',
        'Reading the card…':
            'Lendo o cartão…',
        'Connection failed':
            'A conexão falhou',
        'Choose “Send to Computer” again to continue.':
            'Escolha “Enviar p/ computador” de novo para continuar.',
        '{} of {}':
            '{} de {}',
        'Preparing…':
            'Preparando…',
        'Download complete':
            'Download concluído',
        'New files: {}':
            'Arquivos novos: {}',
        'Network error':
            'Erro de rede',
        '1. On the camera: MENU → Setup → USB Connection → Mass Storage\n2. Plug in the USB cable and turn the camera on\n3. Click Pair':
            '1. Na câmera: MENU → Configuração → Conexão USB → Armazenam. massa\n2. Conecte o cabo USB e ligue a câmera\n3. Clique em Parear',
        'Pairing':
            'Pareando',
        'Please wait…':
            'Aguarde…',
        'Could not pair':
            'Não foi possível parear',
        'Camera paired':
            'Câmera pareada',
        'Unplug the cable, then use Send to Computer on the camera.':
            'Desconecte o cabo e use Enviar p/ computador na câmera.',
        'Camera not found on USB. Check the cable and the Mass Storage mode.':
            'Câmera não encontrada no USB. Confira o cabo e o modo Armazenam. massa.',
        'Pairing failed. Unplug the camera, plug it in again and retry.':
            'Falha no pareamento. Desconecte a câmera, conecte de novo e tente outra vez.',
    },
    "es": {
        'Still no camera?':
            '¿No aparece la cámara?',
        'Camera and computer on the same Wi-Fi (guest networks often block it)':
            'Cámara y computadora en la misma Wi-Fi (las redes de invitados suelen bloquearlo)',
        '“Send to Computer” is running on the camera':
            '“Enviar a ordenador” está activo en la cámara',
        'The firewall allows UDP port 1900':
            'El firewall permite el puerto UDP 1900',
        'Paired with another computer since? Pair again':
            '¿La vinculaste con otra computadora? Vuelve a vincular',
        'Pair again':
            'Vincular de nuevo',
        'Cancelling…':
            'Cancelando…',
        'Download cancelled':
            'Descarga cancelada',
        'The remaining photos will continue automatically.':
            'Las fotos restantes continuarán automáticamente.',
        'Could not listen for the camera. Is Sony for Linux already open?':
            'No se pudo buscar la cámara. ¿Sony for Linux ya está abierto?',
        'Cannot write to the folder':
            'No se puede escribir en la carpeta',
        'Choose another folder in Settings.':
            'Elige otra carpeta en Ajustes.',
        'Not enough disk space':
            'No hay espacio en disco',
        'Free some space, then choose “Send to Computer” again.':
            'Libera espacio y elige “Enviar a ordenador” otra vez.',
        'The camera refused the connection':
            'La cámara rechazó la conexión',
        'Choose “Send to Computer” again. If it keeps failing, pair the camera again.':
            'Elige “Enviar a ordenador” otra vez. Si sigue fallando, vuelve a vincular la cámara.',
        'Lost the connection to the camera':
            'Se perdió la conexión con la cámara',
        'Keep it on and near the router, then choose “Send to Computer” again.':
            'Mantenla encendida y cerca del router y elige “Enviar a ordenador” otra vez.',
        'Something went wrong':
            'Algo salió mal',
        'Try again. If it keeps happening, report it with the details below.':
            'Inténtalo de nuevo. Si persiste, repórtalo con los detalles de abajo.',
        'The pairing tool is not installed. Run the installer again.':
            'La herramienta de vinculación no está instalada. Ejecuta el instalador otra vez.',
        'The camera did not answer. Unplug it, plug it in again and retry.':
            'La cámara no respondió. Desconéctala, conéctala de nuevo y reintenta.',
        'Last 7 days':
            'Últimos 7 días',
        'Last 30 days':
            'Últimos 30 días',
        'All time':
            'Todo el período',
        'No photos in this period':
            'No hay fotos en este período',
        'Reading the card… {}':
            'Leyendo la tarjeta… {}',
        'On the camera, choose MENU → Network → Send to Computer.':
            'En la cámara, elige MENU → Red → Enviar a ordenador.',
        'Both on the same trusted Wi-Fi.':
            'Ambos en la misma Wi-Fi de confianza.',
        'Choose':
            'Elegir',
        'Today only':
            'Solo hoy',
        'All':
            'Todas',
        'Today':
            'Hoy',
        'Yesterday':
            'Ayer',
        'Open photo folder':
            'Abrir carpeta de fotos',
        'Settings':
            'Ajustes',
        'Connection lost':
            'Conexión perdida',
        'Trying again… {} of {}':
            'Intentando de nuevo… {} de {}',
        'Omarchy theme':
            'Tema de Omarchy',
        'Use the colors of your desktop':
            'Usar los colores de tu escritorio',
        'New only':
            'Solo nuevas',
        'Pair once':
            'Empareja una vez',
        'Connect the camera with a USB cable and click Pair camera.':
            'Conecta la cámara con un cable USB y haz clic en Emparejar cámara.',
        'Same Wi-Fi':
            'Misma red Wi-Fi',
        'Camera and computer on the same network you trust.':
            'Cámara y ordenador en la misma red de confianza.',
        'Send':
            'Envía',
        'Pick':
            'Elige',
        'Mark the photos you want, or use “New only” to get everything you do not have yet.':
            'Marca las fotos que quieras, o usa “Solo nuevas” para recibir todo lo que aún no tienes.',
        'How it works':
            'Cómo funciona',
        'Get started':
            'Empezar',
        'Run in background':
            'Ejecutar en segundo plano',
        'Starts with the computer; with “New only”, no click needed':
            'Se inicia con el ordenador; con “Solo nuevas”, sin ningún clic',
        'Show':
            'Mostrar',
        'Nothing new':
            'Nada nuevo',
        'Everything here is already on your computer.':
            'Todo esto ya está en tu ordenador.',
        'Language':
            'Idioma',
        'Save to':
            'Guardar en',
        'Change':
            'Cambiar',
        'Pair camera':
            'Vincular cámara',
        'Only once, with a USB cable':
            'Solo la primera vez, con cable USB',
        'Pair':
            'Vincular',
        'Cancel':
            'Cancelar',
        'Ready to import':
            'Listo para importar',
        'Pair your camera first':
            'Primero, vincula la cámara',
        'Looking for the camera…':
            'Buscando la cámara…',
        'Drag or Shift+click to select several · Ctrl+A selects all':
            'Arrastra o usa Shift+clic para marcar varias · Ctrl+A marca todas',
        'Select all':
            'Marcar todas',
        'Select day':
            'Marcar día',
        'Download':
            'Descargar',
        'Download ({})':
            'Descargar ({})',
        'Already saved':
            'Ya guardada',
        'Back':
            'Volver',
        'Open folder':
            'Abrir carpeta',
        'Camera found':
            'Cámara encontrada',
        'Reading the card…':
            'Leyendo la tarjeta…',
        'Connection failed':
            'Falló la conexión',
        'Choose “Send to Computer” again to continue.':
            'Elige “Enviar a ordenador” otra vez para continuar.',
        '{} of {}':
            '{} de {}',
        'Preparing…':
            'Preparando…',
        'Download complete':
            'Descarga completa',
        'New files: {}':
            'Archivos nuevos: {}',
        'Network error':
            'Error de red',
        '1. On the camera: MENU → Setup → USB Connection → Mass Storage\n2. Plug in the USB cable and turn the camera on\n3. Click Pair':
            '1. En la cámara: MENU → Configuración → Conexión USB → Almacenamiento masivo\n2. Conecta el cable USB y enciende la cámara\n3. Pulsa Vincular',
        'Pairing':
            'Vinculando',
        'Please wait…':
            'Espera…',
        'Could not pair':
            'No se pudo vincular',
        'Camera paired':
            'Cámara vinculada',
        'Unplug the cable, then use Send to Computer on the camera.':
            'Desconecta el cable y usa Enviar a ordenador en la cámara.',
        'Camera not found on USB. Check the cable and the Mass Storage mode.':
            'No se encontró la cámara en el USB. Revisa el cable y el modo Almacenamiento masivo.',
        'Pairing failed. Unplug the camera, plug it in again and retry.':
            'Falló la vinculación. Desconecta la cámara, conéctala de nuevo y reintenta.',
    },
}
MONTHS = {"en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
          "pt": "jan fev mar abr mai jun jul ago set out nov dez".split(),
          "es": "ene feb mar abr may jun jul ago sep oct nov dic".split()}


def _(text):
    return STRINGS.get(config.get("language"), {}).get(text, text)
