# Rotina diária @xiquinhasurtada

Agenda 12 Reels por dia na @xiquinhasurtada (Instagram, vidIQ platformAccountId: ver `fila.json` → `conta_instagram`),
às 10h, 11h, ..., 21h (America/Sao_Paulo, -03:00), com vídeos do perfil @pinoquionatv.

Legenda padrão (exata):

```
#TVアニメ「XIQUINHASURTADA」
今回は「神に祝福された、エンターテイメント界の王、XIQUINHASURTADA」についてお届けします！！
```

## Passos

1. `add_repo` italobragioni/xiquinhasurtada (access push), clone `--depth 1` em `/home/claude/xiquinhasurtada`.
2. Leia `fila.json`. Se `conta_instagram` estiver vazio, pare e avise o Italo (conta ainda não conectada ao vidIQ).
   Se já existir a chave `agendados_AAAA_MM_DD` do dia de hoje, pare (o dia já está agendado).
3. Pegue a próxima lista de Reels: primeiro `a_importar`; se tiver menos de 15, busque mais do perfil pelo Apify
   (`POST https://api.apify.com/v2/acts/lance_api~instagram-reels-downloader-api/run-sync-get-dataset-items?timeout=380`
   com `{"profiles":["pinoquionatv"],"profileContentType":"reels","profileResultsLimit":40}`) e acrescente
   os shortcodes que não estão em `ja_postados`, `pulados_marca_de_terceiro` nem em nenhum `agendados_*`.
   O token do Apify NÃO fica neste repositório (é público): ele vem no prompt da tarefa agendada.
4. Links diretos: o mesmo actor com `{"urls":[".../reel/<shortcode>/", ...]}` → `media.videoUrl` (fbcdn).
   Peça ~16 para sobrar margem; os que falharem ficam em `a_importar` para o dia seguinte.
5. Para cada link: `vidiq_video_upload` com `url` = videoUrl (não conta no limite de 10 do Instagram) →
   baixe o `videoUrl` do GCS com curl (o sandbox não alcança fbcdn).
6. Edite tudo de uma vez: `./editar.sh entrada.mp4 videos/xiquinha_<shortcode>.mp4`.
   - Saída 3 (`PULAR`) = marca se mexe → mova para `pulados_marca_de_terceiro`.
   - Só o @pinoquionatv é trocado automaticamente (pelo @xiquinhasurtada). Nenhum outro @ é coberto.
   - Confira 1 frame editado: só o vídeo dentro da moldura do template, @xiquinhasurtada visível, capa no 1º frame.
7. Precisa de 12 aprovados. Commit `videos/` + `fila.json` e `git -c push.negotiate=true push origin main`.
8. Para cada um: `vidiq_video_upload` com `https://raw.githubusercontent.com/italobragioni/xiquinhasurtada/<sha>/videos/<arquivo>`
   → `vidiq_social_post_draft_create` (media = uploadId, text = legenda padrão, destino INSTAGRAM com publishAt
   `AAAA-MM-DDTHH:00:00-03:00`) → `vidiq_social_post_publish` com postId e revision. Sem legendas pagas.
9. Grave `agendados_AAAA_MM_DD` em `fila.json`, tire os usados de `a_importar`, commit e push.
10. Mande ao Italo (SendUserMessage) um resumo curto: quantos agendados, horários, quantos pulados e por quê.

Regras: gastar o mínimo (nada de legendas/edições pagas do vidIQ);
se não houver 12 vídeos limpos, agende os que tiver a partir das 10h e avise.
