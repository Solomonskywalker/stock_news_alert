import requests
import yfinance
import os
from flask import Flask
from twilio.rest import Client
from datetime import datetime, timedelta





NEWS_URL = "https://newsapi.org/v2/everything"
TICKER_SYMBOL = "TSLA"
COMPANY_NAME = "Tesla Inc"
DATE = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
SORT_BY = "popularity"
LANGUAGE = "en"



app = Flask(__name__)

def news_alert():
    account_sid = os.environ.get("ACCOUNT_SID")
    auth_token = os.environ.get("AUTH_TOKEN")
    apikey = os.environ.get("STOCK_API_KEY")
    client = Client(account_sid, auth_token)


    ticker = yfinance.Ticker(TICKER_SYMBOL)

    df = ticker.history(period="3d")

    if df.empty:
        return "No Stock data found"


    ## STEP 1: Use https://www.alphavantage.co/documentation/#daily
# When stock price increase/decreases by 5% between yesterday and the day before yesterday then print("Get News").

    #TODO 1. - Get yesterday's closing stock price. Hint: You can perform list comprehensions on Python dictionaries. e.g.
    yesterday_closing_price = df["Close"].iloc[-1]
    #TODO 2. - Get the day before yesterday's closing stock price
    before_yesterday_price = df["Close"].iloc[-2]

    #TODO 3. - Work out the percentage difference in price between closing price yesterday and closing price the day before yesterday.
    difference = yesterday_closing_price - before_yesterday_price
    percentage_difference = (difference / before_yesterday_price) * 100
    #TODO 4. - Find the positive difference between 1 and 2. e.g. 40 - 20 = -20, but the positive difference is 20. Hint: https://www.w3schools.com/python/ref_func_abs.asp
    positive_difference = abs(percentage_difference)

    #TODO 5. - If TODO4 percentage is greater than 5 then print("Get News").
    ## STEP 2: https://newsapi.org/
    # Instead of printing ("Get News"), actually get the first 3 news pieces for the COMPANY_NAME.
    status_report = "Stock stable - no alerts sent."

    if positive_difference > 5:
        parameters = {
            "q": COMPANY_NAME,
            "from": DATE,
            "sortBy":SORT_BY,
            "apiKey":apikey,
            "language": LANGUAGE,

        }

    #TODO 6. - Instead of printing ("Get News"), use the News API to get articles related to the COMPANY_NAME.
        response = requests.get(NEWS_URL, params=parameters)
        news_data = response.json()
        articles = news_data["articles"]

#TODO 7. - Use Python slice operator to create a list that contains the first 3 articles. Hint: https://stackoverflow.com/questions/509211/understanding-slice-notation

    ## STEP 3: Use twilio.com/docs/sms/quickstart/python
    #to send a separate message with each article's title and description to your phone number.

#TODO 8. - Create a new list of the first 3 article's headline and description using list comprehension.
        up_down = "🔺" if difference > 0 else "🔻"
        percentage_formatted = f"{abs(percentage_difference):.0f}%"

        three_articles = [(f"{TICKER_SYMBOL}: {up_down}{percentage_formatted}\n"
                           f"Headline: {articles['title']}\n"
                           f"Brief: {articles['description']}")
                          for articles in articles[:3]]

#TODO 9. - Send each article as a separate message via Twilio.
        for article in three_articles:
            message = client.messages.create(
                from_='whatsapp:+14155238886',
                to='whatsapp:+905338620109',
                body=article,
            )
            status_report = f"success: last message was {message.status}"
    return status_report


@app.route('/')
@app.route('/trigger')
def trigger():
    # This runs your stock logic and returns the status string
    result = news_alert()
    return f"<h1>Stock Alert Status</h1><p>{result}</p>"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
#Optional TODO: Format the message like this:
"""
TSLA: 🔺2%
Headline: Were Hedge Funds Right About Piling Into Tesla Inc. (TSLA)?. 
Brief: We at Insider Monkey have gone over 821 13F filings that hedge funds and prominent investors are required to file by the SEC The 13F filings show the funds' and investors' portfolio positions as of March 31st, near the height of the coronavirus market crash.
or
"TSLA: 🔻5%
Headline: Were Hedge Funds Right About Piling Into Tesla Inc. (TSLA)?. 
Brief: We at Insider Monkey have gone over 821 13F filings that hedge funds and prominent investors are required to file by the SEC The 13F filings show the funds' and investors' portfolio positions as of March 31st, near the height of the coronavirus market crash.
"""

