from __future__ import annotations
import os
from datetime import date,datetime,timezone
import pandas as pd
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv
from financiai_stock_signal.providers.finnhub import FinnhubProvider
from financiai_stock_signal.dashboard.watchlist import WATCHLIST
from financiai_stock_signal.portfolio import evaluate_holding
from financiai_stock_signal.providers.fx import FrankfurterFxProvider

load_dotenv();st.set_page_config(page_title="FinanciAI",page_icon="📊",layout="wide")
st.markdown("""<style>.block-container{max-width:1200px;padding-top:1.4rem}.small-note{color:#7d8790;font-size:.85rem}
[data-testid='stMetricValue']{font-size:1.7rem}</style>""",unsafe_allow_html=True)
st.title("FinanciAI")
st.write("A simple way to check market prices, follow companies and see how an investment has changed.")
st.caption("Market information for research and education. Quote timing depends on the data provider and exchange.")

try: api_key=st.secrets.get("FINNHUB_API_KEY",os.getenv("FINNHUB_API_KEY",""))
except Exception: api_key=os.getenv("FINNHUB_API_KEY","")
if not api_key:
    st.error("FINNHUB_API_KEY is missing. Add it to .env locally or Streamlit secrets when deployed.");st.stop()
provider=FinnhubProvider(api_key)

@st.cache_data(ttl=60,show_spinner=False)
def quote(symbol): return provider.quote(symbol)

menu=st.sidebar.radio("Menu",["Market today","Check my investment","Company details","Why markets moved"])
if st.sidebar.button("Refresh market prices"):
    st.cache_data.clear();st.rerun()

if menu=="Market today":
    st.header("Market today")
    st.write("Green means the share price is higher than the previous close. Red means it is lower.")
    symbols=list(WATCHLIST)
    rows=[]
    with st.spinner("Loading market prices..."):
        for symbol in symbols:
            try: rows.append({**quote(symbol),"Company":WATCHLIST[symbol]})
            except Exception: pass
    df=pd.DataFrame(rows)
    if df.empty:st.warning("No market prices were returned. Try again later.");st.stop()
    df["Move"]=df.percent_change.apply(lambda x:"▲ Up" if x>0 else "▼ Down" if x<0 else "– No change")
    df["Price"]=df.price.round(2);df["Change %"]=df.percent_change.round(2)
    up=int((df.percent_change>0).sum());down=int((df.percent_change<0).sum())
    a,b,c=st.columns(3);a.metric("Companies shown",len(df));b.metric("Up today",up);c.metric("Down today",down)
    leaders=df.nlargest(5,"percent_change");losers=df.nsmallest(5,"percent_change")
    l,r=st.columns(2)
    with l:
        st.subheader("Biggest rises in this list");st.dataframe(leaders[["Company","symbol","Price","Change %"]],hide_index=True,use_container_width=True)
    with r:
        st.subheader("Biggest falls in this list");st.dataframe(losers[["Company","symbol","Price","Change %"]],hide_index=True,use_container_width=True)
    st.subheader("All companies")
    st.dataframe(df[["Company","symbol","Price","Change %","Move"]].sort_values("Company"),hide_index=True,use_container_width=True)

elif menu=="Check my investment":
    st.header("Check my investment")
    st.write("Enter what you actually paid. FinanciAI will compare it with the latest available quote and show an estimated gain or loss after the fees, dividends and currency rates you enter.")
    symbol=st.selectbox("Company",list(WATCHLIST),format_func=lambda s:f"{WATCHLIST[s]} ({s})")
    purchase_date=st.date_input("Purchase date",value=date.today())
    mode=st.radio("What do you know?",["I know how much I invested","I know how many shares I bought"],horizontal=True)
    home_currency=st.selectbox("My home currency",["GBP","USD","EUR","INR"],index=0)
    quote_currency=st.selectbox("Share price currency",["USD","GBP","EUR","INR"],index=0 if home_currency=="USD" else 0)
    purchase_price=st.number_input(f"Average price paid per share ({quote_currency})",min_value=0.01,value=100.00,step=0.01)
    q=quote(symbol);current=float(q["price"])
    st.caption(f"Latest available {symbol} quote from the provider: {current:,.2f} {quote_currency}")

    same_currency=home_currency==quote_currency
    if same_currency:
        fx_buy=fx_now=1.0
        st.caption("Home currency and share currency match, so no FX conversion is needed.")
    else:
        st.markdown("##### Currency conversion")
        st.caption("FinanciAI can load current and historical reference FX rates automatically. These are reference rates, not the exact rate or spread your broker charged.")
        fx_provider=FrankfurterFxProvider()
        use_live_fx=st.toggle("Use automatic reference FX rates",value=True)
        if use_live_fx:
            try:
                latest_fx=fx_provider.latest(home_currency,quote_currency)
                historic_fx=fx_provider.historical(home_currency,quote_currency,purchase_date)
                fx_now=latest_fx.rate;fx_buy=historic_fx.rate
                x1,x2=st.columns(2)
                x1.metric(f"Purchase FX: 1 {home_currency}",f"{fx_buy:.6f} {quote_currency}")
                x1.caption(f"Reference date: {historic_fx.rate_date}")
                x2.metric(f"Latest FX: 1 {home_currency}",f"{fx_now:.6f} {quote_currency}")
                x2.caption(f"Reference date: {latest_fx.rate_date}")
            except Exception as exc:
                st.warning(f"Automatic FX could not be loaded: {exc}. Enter rates manually below.")
                use_live_fx=False
        if not use_live_fx:
            st.caption(f"Enter how many {quote_currency} one {home_currency} bought. Example: if £1 bought $1.27, enter 1.27.")
            fx_buy=st.number_input(f"FX rate when bought (1 {home_currency} = ? {quote_currency})",min_value=0.000001,value=1.25,step=0.01,format="%.6f")
            fx_now=st.number_input(f"FX rate now (1 {home_currency} = ? {quote_currency})",min_value=0.000001,value=1.25,step=0.01,format="%.6f")

    if mode=="I know how much I invested":
        amount=st.number_input(f"Amount used to buy shares ({home_currency}, before fees)",min_value=0.01,value=1000.00,step=10.00)
        shares=(amount*fx_buy)/purchase_price
    else:
        shares=st.number_input("Number of shares",min_value=0.000001,value=10.0,step=1.0,format="%.6f")
        amount=(shares*purchase_price)/fx_buy

    with st.expander("Fees and dividends",expanded=True):
        buy_fee=st.number_input(f"Buying fee / commission ({home_currency})",min_value=0.0,value=0.0,step=1.0)
        other_fees=st.number_input(f"Other costs already paid ({home_currency})",min_value=0.0,value=0.0,step=1.0,help="For example platform, FX or transaction charges. Enter only costs you actually paid.")
        dividends=st.number_input(f"Net dividends received so far ({home_currency})",min_value=0.0,value=0.0,step=1.0,help="Use the cash amount actually received after any withholding tax.")

    if st.button("Calculate my result",type="primary"):
        result=evaluate_holding(amount,purchase_price,current,fx_buy,fx_now,buy_fee,other_fees,dividends)
        st.divider();st.subheader("Your result")
        c1,c2,c3,c4=st.columns(4)
        c1.metric("Cash put in",f"{result.net_cash_invested_home:,.2f} {home_currency}")
        c2.metric("Shares",f"{result.shares:,.6f}")
        c3.metric("Value now + dividends",f"{result.net_value_home:,.2f} {home_currency}")
        c4.metric("Return",f"{result.return_pct:+.2f}%")
        st.write(f"Current share value: **{result.current_market_value_home:,.2f} {home_currency}**")
        st.write(f"Dividends entered: **{result.dividends_home:,.2f} {home_currency}**")
        st.write(f"Fees/costs entered: **{result.total_fees_home:,.2f} {home_currency}**")
        if result.status=="up":st.success(f"Based on your inputs, the holding is up **{result.profit_loss_home:,.2f} {home_currency}** ({result.return_pct:.2f}%).")
        elif result.status=="down":st.error(f"Based on your inputs, the holding is down **{abs(result.profit_loss_home):,.2f} {home_currency}** ({abs(result.return_pct):.2f}%).")
        else:st.info("Based on your inputs, the holding is approximately unchanged.")
        st.caption(f"Purchase date recorded: {purchase_date}. This estimate uses the prices, FX rates, fees and dividends you entered. It does not calculate tax, automatically reconstruct historical FX, handle stock splits, partial sales, dividend reinvestment or multiple purchase lots.")

elif menu=="Company details":
    st.header("Company details")
    symbol=st.selectbox("Choose a company",list(WATCHLIST),format_func=lambda s:f"{WATCHLIST[s]} ({s})")
    q=quote(symbol);a,b,c,d=st.columns(4)
    a.metric("Latest price",f"{q['price']:,.2f}",f"{q['percent_change']:+.2f}%")
    b.metric("Today's open",f"{q['open']:,.2f}");c.metric("Today's high",f"{q['high']:,.2f}");d.metric("Today's low",f"{q['low']:,.2f}")
    st.subheader("Recent headlines")
    try:
        news=provider.company_news(symbol,7)[:15]
        if not news:st.info("No recent headlines returned by the provider.")
        for n in news:st.markdown(f"**[{n.title}]({n.url})**  \n{n.source} · {n.published_at:%d %b %Y %H:%M UTC}")
    except Exception as exc:st.warning(f"News could not be loaded: {exc}")

else:
    st.header("Why markets moved")
    st.write("Examples of public statements, product news and company results that happened around large market moves. These examples show association, not proof that one headline caused a move by itself.")
    cases=pd.read_csv("data/case_studies/word_of_mouth_cases.csv")
    for _,row in cases.iterrows():
        with st.expander(f"{row['date']} · {row['entity']} · {row['polarity'].title()}"):
            st.write(row["public_narrative"]);st.write("**Reported market response:**",row["reported_market_move"])
            st.write("**Important context:**",row["caution"]);st.markdown(f"[Source]({row['source_url']})")
