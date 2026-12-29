# Python으로 분석한 온라인 커뮤니티 게시글

게시글에서 어떤 주제가 자주 함께 등장하는지 LDA로 살펴봤습니다. 한 글에 여러 관심사가 섞이는 경우에는 문장별로 키워드를 대조해 범주를 나눴습니다.

기존 Python 노트북을 활용하고 일부 코드를 수정한 프로젝트입니다. [당시 사용한 코드 발췌](analysis_notes.md)에서 포트폴리오에 나온 분석 과정을 볼 수 있습니다. 아래 스크립트는 해당 작업을 공개용 예시로 다시 구성한 버전입니다. 실제 게시글과 댓글, 계정 정보는 포함하지 않았습니다.

## 분석 과정

| 파일 | 처리 내용 | 결과 |
| --- | --- | --- |
| [collect_posts.py](collect_posts.py) | Selenium으로 지정한 카페 게시글의 제목, 본문, 화면에 표시된 댓글 수집 | posts.csv |
| [clean_posts.py](clean_posts.py) | pandas로 결측값과 중복 처리, 광고성 표현이 있는 글 제외, 공백 정리 | documents.csv |
| [lda_topics.py](lda_topics.py) | Gensim으로 토픽 수 1~19개 비교, 토픽별 대표 단어 4개 추출 | scores.csv, coherence.png, topic_words.csv |
| [classify_sentences.py](classify_sentences.py) | KSS로 문장 분리, 원문 번호 유지, 키워드별 범주 판정 | sentences.csv |

## 분석 결과를 읽는 방법

포트폴리오의 그래프에서는 토픽이 **5개**일 때 일관성 점수(Coherence Score)가 약 **0.378**로 가장 높았습니다. 당시에는 그래프를 보고 토픽 수를 정했습니다. 공개용 예시는 난수 시드를 고정하고 점수가 가장 높은 토픽 수를 자동으로 선택합니다. 원본에서 TF-IDF 벡터로 계산했던 로그 퍼플렉시티도 공개 예시에서는 학습과 같은 단어 빈도 벡터로 계산합니다.

문장 분류에 사용한 **4개 범주**는 LDA와 별도로 정한 기준입니다. 예를 들어 ‘베란다에 상추 모종을 심었어요’는 주거 환경 키워드 1개와 텃밭 키워드 2개가 일치해 텃밭으로 분류합니다. 같은 키워드는 한 번만 세며 동점이면 사전 순서상 첫 범주를 선택합니다. 일치하는 단어가 없으면 미분류로 남깁니다.

## 예시 실행

Python 3.11 환경에서 저장소 루트를 기준으로 실행합니다. 예시 CSV는 새로 만든 소량의 가상 데이터입니다. 포트폴리오의 수치를 재현하거나 토픽 수를 결정하기에는 표본이 작습니다.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n examples/posts.csv posts.csv
python clean_posts.py
python classify_sentences.py
```

LDA는 별도 입력을 사용합니다. 직접 준비한 데이터를 쓰려면 문서마다 한 행씩 `Mecab_token` 열에 공백으로 구분한 단어를 넣습니다. 전처리 스크립트는 형태소 분석을 수행하지 않습니다.

```bash
cp -n examples/tokens_종인.csv .
python lda_topics.py
```

웹 수집은 선택 사항입니다. Chrome이 설치된 환경에서 수집이 허용된 게시글 URL을 `python collect_posts.py` 뒤에 인수로 전달합니다. 기존 posts.csv가 있으면 덮어쓰지 않습니다. 기존 노트북의 검색 및 연도별 순회 대신 지정한 URL만 읽습니다. 사이트 구조와 댓글 로딩 시점에 따라 선택자나 대기 조건을 조정해야 합니다.
