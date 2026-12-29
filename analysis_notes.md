# 기존 노트북의 주요 코드

기존 코드를 활용하고 일부 수정하면서 사용한 셀을 발췌했습니다. 각 셀은 앞 단계에서 만든 변수에 의존합니다. 독립 실행용 예시는 저장소의 Python 파일을 참고하세요.

## 수집한 게시판 이름과 날짜 정리

```python
#날짜 포멧 '2023.03.20.' 위 형태로 포맷
import re

formatted_dates = []
#게시판 제목 포맷
formatted_boards = []


# for board_title in board_titles:
#     formatted_boards.append(board_title.split("\n")[0])

# for date in [str(d[0]) for d in dates]:
#     date_str = re.search(r'\d{4}\.\d{2}\.\d{2}\.', date).group(0)
#     formatted_dates.append(date_str)


# 코드 수정
# board_titles 처리
for board_title in board_titles:
    if not board_title:
        print("WARNING: board_title is missing.")
        formatted_boards.append("Unknown Board")
    else:
        formatted_boards.append(board_title.split("\n")[0])

# dates 처리
for date in dates:
    if not date:
        print("WARNING: date is missing.")
        formatted_dates.append('Unknown Date')
    else:
        match = re.search(r'\d{4}\.\d{2}\.\d{2}\.', str(date[0]))
        date_str = match.group(0) if match else 'Unknown Date'
        formatted_dates.append(date_str)


# 리스트 길이를 최소 길이로 맞춤
min_len = min(len(search_keywords), len(formatted_boards), len(titles), len(reviews), len(comments), len(formatted_dates))

search_keywords = search_keywords[:min_len]
formatted_boards = formatted_boards[:min_len]
titles = titles[:min_len]
reviews = reviews[:min_len]
comments = comments[:min_len]
formatted_dates = formatted_dates[:min_len]

# ===데이터 합치기===

data = {'keyword' : search_keywords,
        'board' : formatted_boards,
        'title' : titles,
        'body' : reviews,
        'comment' : comments,
        'date': formatted_dates}

dataDF = pd.DataFrame(data)
```

## 제목, 본문, 댓글 결합

```python
# 위에서 Null값이 나오면 공백으로 수정 (Null 값 포함해서 doc로 합치면 Null값으로 반환됨)
df['body'] = df['body'].fillna('') 

print(df.isnull().values.any()) # 제거되었는지 확인
# 제목, 본문, 댓글 합쳐 하나의 document로 만들기

df.loc[:,'doc'] = df['title'] + ' ' + df['body'] + ' ' + df['comment']
```

## 단어 빈도 벡터와 TF-IDF 계산

```python
# Create Dictionary
id2word = corpora.Dictionary(data1['Mecab_token'])


# Create Corpus: Term Document Frequency
corpus = [id2word.doc2bow(text) for text in data1['Mecab_token']]


tfidf = models.TfidfModel(corpus)
corpus_tfidf = tfidf[corpus]
from pprint import pprint
for doc in corpus_tfidf:
    pprint(doc)
    break
```

## 토픽 수별 평가와 시각화

```python
# perlplexity혼란도: 낮을수록 좋다.
import gensim
import matplotlib.pyplot as plt
perplexity_values = []
for i in range(1,20): # 여기 조정하기
    ldamodel = gensim.models.ldamodel.LdaModel(corpus, num_topics=i, id2word = id2word)
    perplexity_values.append(ldamodel.log_perplexity(corpus_tfidf))
x = range(1,20)
plt.plot(x, perplexity_values)
plt.xlabel("Number of topics")
plt.ylabel("Perplexity score")
plt.show()
# 유사도: 높을수록 좋음.
# 정말 오래걸림...ㅎㅎ 

from gensim.models.ldamodel import LdaModel 
from gensim.models.callbacks import CoherenceMetric 
from gensim import corpora 
from gensim.models.callbacks import PerplexityMetric 
import logging 
from gensim.models.coherencemodel import CoherenceModel

preprocessed_docs = [' '.join(doc) for doc in data1['Mecab_token']]

coherence_values = []
for i in range(1,20):
    ldamodel = gensim.models.ldamodel.LdaModel(corpus, num_topics=i, id2word = id2word)
    coherence_model_lda = CoherenceModel(model=ldamodel, texts=data1.Mecab_token.values.tolist(), dictionary=id2word,topn=10) #상위 10개의 단어들을 이용하여 유사도를 알아본다.
    coherence_lda = coherence_model_lda.get_coherence()
    coherence_values.append(coherence_lda)
x = range(1,20)
plt.plot(x, coherence_values)
plt.xlabel("Number of topics")
plt.ylabel("coherence score")
plt.show()
```

## 모델 저장과 대표 단어 추출

```python
# 위 그래프를 바탕으로 임의의 K 선정
num_topics=5
ldamodel = gensim.models.ldamodel.LdaModel(corpus, num_topics=num_topics,per_word_topics=True, eval_every = 1,
                                           id2word = id2word, passes=4, alpha=[0.01]*num_topics, eta=[0.01]*len(id2word.keys()))
for idx, topic in ldamodel.print_topics(-1):
    print('Topic: {} Word: {}'.format(idx, topic))

#모델저장
ldamodel.save('lda.model')
import pandas as pd

topic_dfs = []

for i in range(5):
    words = ldamodel.show_topic(i, topn=4)
    topic_words = [(word, prob) for word, prob in words]  # Separate word and probability

    df = pd.DataFrame(topic_words, columns=[f'topic{i}_word', f'topic{i}_prob'])
    topic_dfs.append(df)


empty=[]
for n in range(len(topic_dfs)):
    topic_df = topic_dfs[n]
    empty.append(topic_df)

final_lda=pd.concat(empty, axis=1)
final_lda.to_csv('topic_words.csv')
final_lda
```

## 원문 번호를 유지한 문장 분리

```python
from tqdm import tqdm
sentences=[]
reviewer_idx=[]
sentence=df.Content.values.tolist()

for i in tqdm(range(len(sentence))):
    for sent in kss.split_sentences(sentence[i]):
        sentences.append(sent)
        reviewer_idx.append(i)

sent=pd.DataFrame({'reviewer_id':reviewer_idx, 'review':sentences})
sent.to_excel('sentences.xlsx')
sent.head()
```

## 범주별 키워드 집계와 미분류 처리

```python
sent_list = sent.review.values.ravel().tolist()

def calculate_keyword_frequency(data, keywords, topic_num):
    list_=[]
    for row in data:

        # total 초기화
        total=0

        # 키워드별 빈도수를 저장할 딕셔너리 초기화
        frequencies = {keyword: 0 for keyword in keywords}

        for keyword in keywords:
            if keyword in row:
                frequencies[keyword] += 1

        # value값 다 더하기
        for value in frequencies.values():
            total+=value

        list_.append(total)

    return pd.DataFrame({topic_num: list_})

to=[]
for i in range(1, col_num):
    result = calculate_keyword_frequency(sent_list, dic[f'action_{i}'], f'action_{i}')
    to.append(pd.DataFrame(result))
to.append(sent)

total=pd.concat(to, axis=1)



#-------------------------자신의 action 번호에 맞게 변경 필요---------------------------

# dictionary점수 모든 열이 0인 값 vs. 0이 아닌값을 분리
zero_rows = total[(total['action_1'] == 0)&(total['action_2'] == 0) &
                  (total['action_3'] == 0)& (total['action_4'] == 0)]

non_zero_rows = total[~((total['action_1'] == 0)&(total['action_2'] == 0) &
                        (total['action_3'] == 0)& (total['action_4'] == 0))]


#-------------------------------------------------------------



# 키워드 빈도 합이 가장 큰 값을 가지는 action을 최종 action으로 할당
col=[f'action_{i}' for i in range(1, col_num)]
max_column = non_zero_rows[col].idxmax(axis=1)

non_zero_rows['final_action_num']=[_[-1:] for _ in max_column]

print(non_zero_rows.final_action_num.value_counts())

display(non_zero_rows)
display(zero_rows)

print('재할당 후 reviewer 수: ',len(non_zero_rows.reviewer_id.unique()), '\n원래 전체 reviewer 수: ', len(df))
```
