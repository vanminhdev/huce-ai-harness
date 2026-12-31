from datetime import datetime, timedelta

HAN_HUY = timedelta(hours=2)

def duoc_huy(bay_gio: datetime, gio_da: datetime) -> bool:
    """Khách được hủy khi còn ít nhất 2 giờ trước giờ đá."""
    return gio_da - bay_gio >= HAN_HUY
