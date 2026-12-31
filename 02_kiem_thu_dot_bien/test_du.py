from datetime import datetime, timedelta
from huy import duoc_huy

DA = datetime(2027, 1, 5, 18)

def test_som():
    assert duoc_huy(DA - timedelta(hours=5), DA)

def test_muon():
    assert not duoc_huy(DA - timedelta(minutes=30), DA)

def test_dung_moc():
    assert duoc_huy(DA - timedelta(hours=2), DA)
