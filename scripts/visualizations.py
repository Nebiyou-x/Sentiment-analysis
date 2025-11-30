import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/processed/reviews_processed.csv")

for bank in df.bank.unique():
    sub = df[df.bank==bank]
    sub.rating.value_counts().sort_index().plot(kind='bar')
    plt.title(f"Rating distribution - {bank}")
    plt.xlabel("Rating")
    plt.ylabel("Count")
    plt.tight_layout()
    plt.savefig(f"reports/{bank}_rating_dist.png")
    plt.clf()


import seaborn as sns
sns.boxplot(data=df, x="rating", y="sentiment_score")
plt.title("Sentiment score by rating")
plt.savefig("reports/sentiment_by_rating.png")
