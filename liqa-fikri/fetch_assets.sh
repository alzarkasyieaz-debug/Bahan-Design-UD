#!/bin/sh
# Muat turun semula bahan dari folder Google Drive "Liqa" (perlu akses pautan)
cd "$(dirname "$0")"; mkdir -p assets/photos assets/videos assets/fonts
dl(){ curl -sL -o "$2" "https://drive.google.com/uc?export=download&id=$1"; }
i=1; for id in 18caN_BV2ZWjAgh09fF1lKqmDGqBdvnKM 1Wnw0_tQHDdZz6VPSovkxiwHSblhLdsUl 1Npnzm_Fzfzwdqydgugdx8cua4gGP9ZRM 1Dr6QmMcgqmdq1Ur0pSMY6SgA4Ce-7mVH 1HFx9cXbF1tDM7iooddrEJCTIO_vbIqYH 1kX_Fl-zH1wEk5lRyXnHSKIH9lX_LtXXK 1myUf0qzICld1_5uhKlGBKuz0_vxJ4arA 1yCn4cA6ur8OMFhxmnDbZDiUkVjbDOO3p 1_d8-5pXaO3DasXBwJyaxmyPWEndEd2Vs 1be6nN0XxED3uqabgz-rOkpqkxn3UqRH3 1bI5P12ytQZGIF1adi2-Auk-nrXKnY0DB; do dl $id $(printf assets/videos/v%02d.mp4 $i); i=$((i+1)); done
i=1; for id in 16fjXH828oOjCceTJHywU7UI9S_IaTeli 1wt2vaa2jeeWQbvj1SVNqxM2AqkqGRBnI 1fefFhKgtfLErfPz0jlw9MF1jRpJ-8j38 1ESxuyYbKArEE4IKqDE5l_SRHTd_UNAD3 1xIJn2treo4-V-fgItuaDznpkOAWj2gyY 1_piRHsAFcwYE29ScltT667WPfGIWiy2t 1S_CZVjzrCXCzNA5LeYn-aj9Uwg0ilmx8 1J5Hf2BJrTs8j2fe4LYCBLW08D9i432ys 1IWkgrVGpUdtWW7QylxJdJ5QuwFBNlmVy 1EXypn7ZTRc2gy6PVmWS5PdZaO-Yb9Est 1LaVqwGP6iKp6mJ5qFPWuuW_uPbl1JfPj 1Keb9WSsStOplLj9913D9m0ZJCzmSe9g8 1RYx7rnhcAhstWR0MVGc9IyCZHb6161B_ 16THG-h6gfJrDqcqDinJVhlbUqXZs9jAu 1nkzlFsVfOBlTb-zhiH8MinN1IDqmArUI 1qr1qjsIbTAi54pHu7i5GUVU_OKieZU-I 1PfAVmWZ4VibhymmCWMwZEh6W1db33pXC 1DKSZLghpPGEy28ROezgF1Th8HSrSTwFs 1yu1PUtZ9Wy8Cib0oO_rNzXZbspNejgmD 1pAQ-5dQYv1A44lGr90A54yXvth5AI5sJ 1pzwMkwTvkv6B89OErZPntfRI_d7EeeG2 1ovp3pO0QVwvtQpFz89A7w9F2-4xZ-nNq 1aIwkDrsonK_AuOC6Z1mAsUUNzLmgo5u6 1mElqtynmEHEtRacamOk4fyhu3SAUakas 1dIkd_qpIFhf-NKq-z3FcmOr5fB30UDOs 1JKSfyjNeCgBZ-ZKflMJvwlLxjkP5PvEJ; do dl $id $(printf assets/photos/p%02d.jpg $i); i=$((i+1)); done
rm -f assets/photos/p07.jpg   # pendua p06
F=https://raw.githubusercontent.com/google/fonts/main/ofl
curl -sL -o assets/fonts/Cinzel.ttf "$F/cinzel/Cinzel%5Bwght%5D.ttf"
curl -sL -o assets/fonts/Montserrat.ttf "$F/montserrat/Montserrat%5Bwght%5D.ttf"
curl -sL -o assets/fonts/Cormorant.ttf "$F/cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf"
