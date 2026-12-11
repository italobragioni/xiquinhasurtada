# Rotina diária @xiquinhasurtada

Agenda 20 Reels por dia na @xiquinhasurtada (Instagram, vidIQ platformAccountId `29614883264813911`) em 2 lotes,
um vídeo a cada 2 minutos (America/Sao_Paulo, -03:00):

- Lote 1: 11:00, 11:02, ..., 11:18 (10 vídeos)
- Lote 2: 17:00, 17:02, ..., 17:18 (10 vídeos)

Perfis de origem (todos do Italo): `pinoquionatv`, `sigaogrinch`, `biscoitonoelito`, `oculto.spider`, `emiliasurtada365`.
Misture os perfis ao longo dos horários (não pôr dois do mesmo perfil seguidos quando der).

Legenda padrão (exata):

```
#TVアニメ「XIQUINHASURTADA」
今回は「神に祝福された、エンターテイメント界の王、XIQUINHASURTADA」についてお届けします！！
```

## Templates

- `template.png` → **feed** (lotes agendados das 11h e 17h). É o padrão do `./editar.sh`.
- `template_teste.png` → **Reels de teste** (Trial Reels): `./editar.sh entrada.mp4 saida.mp4 template_teste.png`.
  Reel de teste não dá para agendar: publica na hora com `vidiq_instagram_publish_reel` + `trialParams` (graduação MANUAL),
  só quando o Italo pedir. Vídeos de teste ficam em `videos_teste/` e são registrados em `reels_de_teste` no `fila.json`.

## Passos

1. `add_repo` italobragioni/xiquinhasurtada (access push), clone `--depth 1` em `/home/claude/xiquinhasurtada`.
   `pip install --break-system-packages opencv-python-headless numpy` se faltar; ffmpeg precisa estar instalado.
2. Leia `fila.json`. Se já existir `agendados_AAAA_MM_DD` de hoje, pare (o dia já está agendado).
3. Confira a conta com `vidiq_social_account_list`: se a @xiquinhasurtada estiver com `canPublish` false, NÃO agende;
   gere o link com `vidiq_social_account_connect` (platformAccountId acima) e mande ao Italo pelo SendUserMessage,
   com o link em bloco de código e a dica: copiar e colar numa aba privada do Safari, entrar com a @xiquinhasurtada.
4. Busque Reels novos pelo Apify (token vem no prompt da tarefa, nunca grave no repositório):
   `POST https://api.apify.com/v2/acts/lance_api~instagram-reels-downloader-api/run-sync-get-dataset-items?timeout=380`
   (header `Authorization: Bearer <token>`) com
   `{"profiles":[...5 perfis...],"profileContentType":"reels","profileResultsLimit":10}`.
   Ignore itens cujo `inputUrl` não seja de um dos 5 perfis, vídeos com mais de 65 s ou menos de 6 s, e shortcodes que já
   estão em `ja_postados`, `pulados_*` ou em qualquer `agendados_*`. Separe ~28 candidatos para sobrar margem.
5. Para cada candidato: `vidiq_video_upload` com `url` = `media.videoUrl` (fbcdn; não conta no limite de 10 do Instagram)
   → baixe o `videoUrl` do GCS com curl (o sandbox não alcança fbcdn).
6. Confira 1 frame de cada original (contact sheet). PULE e grave em `pulados_cassino`: vídeos com jogo de cassino/slot/aposta
   (ex.: "Gates of Olympus", "PRÊMIO R$", roleta). Pule também conteúdo impróprio.
7. Edite: `./editar.sh entrada.mp4 videos/xiquinha_<shortcode>.mp4` (até 4 em paralelo).
   - Todas as marcas d'água dos perfis do Italo são trocadas pelo @xiquinhasurtada no mesmo lugar (automático):
     o script procura cada `marca_*.png` (@pinoquionatv, @biscoitonoelito, @emiliasurtada365, @comedia24hz).
     Se aparecer um @ de perfil do Italo que ainda não tem referência, recorte a marca de um frame (tons de cinza,
     na resolução original do Reel) e salve como `marca_<perfil>.png`. @oculto.spider não tem marca dentro do vídeo.
   - Vídeo com texto escrito (legenda, frase) → rode com `SEM_ESPELHO=1` para o texto não sair invertido.
   - Se o recorte automático pegar o cabeçalho do template de origem (nome/frase do perfil) ou cortar demais,
     rode de novo com `CROP_FORCADO=crop=W:H:X:Y` (ex.: oculto.spider `crop=720:860:0:410`).
   - Saída 3 (`PULAR`) = marca se mexe → `pulados_marca_de_terceiro`.
   - Confira 1 frame de cada vídeo editado: só o vídeo dentro da moldura, nada de cabeçalho do template antigo,
     texto não espelhado, capa no 1º frame.
8. Precisa de 20 aprovados (se faltar, busque mais Reels com `profileResultsLimit` maior; se mesmo assim faltar,
   agende os que tiver a partir do início de cada lote e avise). Commit `videos/` + `fila.json` e
   `git -c push.negotiate=true push origin main`.
9. Para cada um: `vidiq_video_upload` com `https://raw.githubusercontent.com/italobragioni/xiquinhasurtada/<sha>/videos/<arquivo>`
   → `vidiq_social_post_draft_create` (media = uploadId, text = legenda padrão, destino INSTAGRAM com publishAt
   `AAAA-MM-DDTHH:MM:00-03:00`) → `vidiq_social_post_publish` com postId e revision.
   O aviso de "pacing too_close" do vidIQ é esperado: o Italo escolheu 2 minutos de intervalo, mantenha os horários.
   Sem legendas/edições pagas do vidIQ.
10. Grave `agendados_AAAA_MM_DD` em `fila.json`, commit e push. Apague os `videos/*.mp4` com mais de 3 dias
    para o repositório não crescer demais.
11. Mande ao Italo (SendUserMessage) um resumo curto: quantos agendados em cada lote, quantos pulados e por quê.

Regras: gastar o mínimo (edição local com ffmpeg); trocar só os @ dos perfis do Italo (marca_*.png), nunca de terceiros;
nunca publicar vídeo de cassino/aposta.
