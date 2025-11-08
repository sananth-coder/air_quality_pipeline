import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def visualize(df):
    if df.empty:
        print("❌ No data to visualize.")
        return

    # Convert date_utc to datetime if not already
    df['date_utc'] = pd.to_datetime(df['date_utc'])

    # Example 1: Average value per parameter
    avg_param = df.groupby('parameter')['value'].mean().sort_values()
    plt.figure(figsize=(10, 6))
    sns.barplot(x=avg_param.index, y=avg_param.values, hue=avg_param.index, palette='viridis', legend=False)
    plt.title("Average Air Quality Value per Parameter")
    plt.ylabel("Average Value")
    plt.xlabel("Parameter")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

    # Example 2: Time series for a specific city
    city = df['city'].iloc[0]  # pick first city for demo
    city_df = df[df['city'] == city].sort_values('date_utc')
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=city_df, x='date_utc', y='value', hue='parameter', marker='o')
    plt.title(f"Air Quality over Time in {city}")
    plt.ylabel("Value")
    plt.xlabel("Date")
    plt.xticks(rotation=45)
    plt.legend(title='Parameter')
    plt.tight_layout()
    plt.show()
