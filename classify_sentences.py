"""문장에 포함된 서로 다른 키워드 수로 범주를 정한다."""
import pandas as pd

# 공개용 예시 사전. 동점이면 앞에 있는 범주를 선택한다.
GROUPS = {
    "식물 관리": ["화분", "분갈이", "뿌리", "물주"],
    "텃밭": ["텃밭", "상추", "모종", "수확"],
    "인테리어": ["인테리어", "소품", "거실", "조명"],
    "주거 환경": ["창문", "베란다", "벌레", "방충망"],
}


def classify(sentence):
    scores = {key: sum(word in sentence for word in words) for key, words in GROUPS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "미분류"


def split_posts(df, split):
    rows = [(row.post_id, sentence, classify(sentence))
            for row in df.itertuples() for sentence in split(row.doc)]
    return pd.DataFrame(rows, columns=["post_id", "sentence", "category"])


if __name__ == "__main__":
    import kss

    result = split_posts(pd.read_csv("documents.csv"), kss.split_sentences)
    result.to_csv("sentences.csv", index=False)
