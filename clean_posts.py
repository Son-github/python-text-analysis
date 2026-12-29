"""제목, 본문, 댓글을 하나의 문서로 정리한다."""
import pandas as pd


def clean(df):
    df = df[["title", "body", "comment"]].fillna("").drop_duplicates().copy()
    df.loc[:, 'doc'] = df['title'] + ' ' + df['body'] + ' ' + df['comment']
    doc = df.doc.str.replace("댓글 없음", "", regex=False)
    doc = doc.str.replace(r"\s+", " ", regex=True).str.strip()
    keep = doc.ne("") & ~doc.str.contains(r"체험단|무료체험|\(협찬\)")
    return doc[keep].drop_duplicates().rename_axis("post_id").reset_index()


if __name__ == "__main__":
    clean(pd.read_csv("posts.csv", dtype=str)).to_csv("documents.csv", index=False)
