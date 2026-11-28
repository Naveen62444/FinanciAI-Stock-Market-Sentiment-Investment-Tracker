from financiai_stock_signal.report import signal_label

def test_signal_thresholds():
    assert signal_label(.61)=="upward bias"
    assert signal_label(.39)=="downward bias"
    assert signal_label(.50)=="uncertain"
