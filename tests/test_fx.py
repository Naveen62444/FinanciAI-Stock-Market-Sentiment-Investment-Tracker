from financiai_stock_signal.providers.fx import FrankfurterFxProvider

def test_same_currency_does_not_need_network():
    rate=FrankfurterFxProvider().latest("GBP","GBP")
    assert rate.rate==1.0
