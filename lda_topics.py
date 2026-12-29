"""공백으로 나눈 토큰을 사용해 토픽 수별 일관성을 비교한다."""
import pandas as pd


def analyze(path="tokens_종인.csv", limit=19):
    import matplotlib.pyplot as plt
    from gensim import corpora
    from gensim.models import LdaModel, CoherenceModel

    data = pd.read_csv(path, dtype=str)
    texts = [s.split() for s in data.Mecab_token.dropna() if s.strip()]
    if not texts or limit < 1:
        raise ValueError("토큰과 토픽 수를 확인하세요.")
    id2word = corpora.Dictionary(texts)
    corpus = [id2word.doc2bow(text) for text in texts]
    scores = []
    for i in range(1, limit + 1):
        model = LdaModel(corpus, num_topics=i, id2word=id2word, random_state=42)
        metric = CoherenceModel(model=model, texts=texts, dictionary=id2word,
                                topn=10, coherence="c_v", processes=1)
        scores.append((i, metric.get_coherence(), model.log_perplexity(corpus)))
    results = pd.DataFrame(scores, columns=["topics", "coherence", "log_perplexity"])
    results.to_csv("scores.csv", index=False)
    results.plot(x="topics", y="coherence", legend=False, ylabel="Coherence Score")
    plt.savefig("coherence.png", bbox_inches="tight")
    plt.close()
    best = int(results.loc[results.coherence.idxmax(), "topics"])
    final = LdaModel(corpus, num_topics=best, id2word=id2word, random_state=42)
    rows = [(i, word, prob) for i in range(best) for word, prob in final.show_topic(i, topn=4)]
    pd.DataFrame(rows, columns=["topic", "word", "probability"]).to_csv("topic_words.csv", index=False)
    return results


if __name__ == "__main__":
    analyze()
