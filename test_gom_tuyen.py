import random
import re
import inspect
import threading

import gom_tuyen
from gom_tuyen import find_route

ROUTES = ["BT-02", "Q1-01", "Q1-07", "Q3-02", "TD-05", "TD-11"]


def run_with_limit(routes, route, seconds=2):
    """Chạy find_route trong luồng phụ; quá thời hạn nghĩa là hàm bị treo."""
    box = {}
    worker = threading.Thread(target=lambda: box.update(value=find_route(routes, route)), daemon=True)
    worker.start()
    worker.join(seconds)
    assert not worker.is_alive(), f"find_route bị treo với {route!r}"
    return box["value"]


def test_kich_ban_cua_de():
    expected = {"Q1-07": 2, "BT-02": 0, "Q1-01": 1, "TD-11": 5, "Q2-04": None, "AA-00": None}
    for route, position in expected.items():
        assert run_with_limit(ROUTES, route) == position


def test_list_nho_va_bien():
    assert run_with_limit([], "Q1-01") is None
    assert run_with_limit(["M"], "A") is None and run_with_limit(["M"], "Z") is None
    assert run_with_limit(["M"], "M") == 0
    assert run_with_limit(["A", "B"], "A") == 0 and run_with_limit(["A", "B"], "B") == 1
    assert run_with_limit(["A", "B"], "C") is None


def test_moi_tuyen_va_ma_khong_co():
    random.seed(7)
    for _ in range(200):
        size = random.randint(0, 40)
        routes = sorted({f"Q{random.randint(1, 9)}-{random.randint(0, 99):02d}" for _ in range(size)})
        for position, route in enumerate(routes):
            assert run_with_limit(routes, route) == position
        for _ in range(5):
            probe = f"Q{random.randint(0, 9)}-{random.randint(0, 99):02d}"
            if probe not in routes:
                assert run_with_limit(routes, probe) is None


def test_500_tuyen_toi_da_9_vong_va_khong_dung_in_index_bisect():
    class Counted(str):
        calls = 0
        def __eq__(self, other):           # mỗi vòng chưa dừng có đúng một phép ==
            Counted.calls += 1
            return str.__eq__(self, other)
        __hash__ = str.__hash__

    routes = [Counted(f"R{i:03d}") for i in range(500)]
    worst = 0
    for probe in [f"R{i:03d}" for i in range(500)] + ["A", "Z", "R100x", "R250x"]:
        Counted.calls = 0
        find_route(routes, probe)
        worst = max(worst, Counted.calls)
    assert worst <= 9

    code = "\n".join(line.split("#")[0] for line in inspect.getsource(gom_tuyen.find_route).splitlines())
    assert not re.search(r"\bin\b|\.index\(|bisect", code)
