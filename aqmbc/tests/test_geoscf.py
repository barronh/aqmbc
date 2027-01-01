def test_download_window_opendap_respects_sleep(monkeypatch, tmp_path):
    """Regression test for #9: sleep must not be overwritten."""
    import time
    from types import SimpleNamespace
    import numpy as np
    import pandas as pd
    import xarray as xr
    from aqmbc import options
    from aqmbc.models import geoscf

    times = pd.date_range('2024-01-01', periods=2, freq='h')
    coords = {
        'time': times,
        'lat': [0.0, 1.0],
        'lon': [0.0, 1.0],
    }
    shape = (len(times), 2, 2)
    mf = xr.Dataset(
        {'zl': (('time', 'lat', 'lon'), np.ones(shape))},
        coords=coords,
    )
    cf = xr.Dataset(
        {'O3': (('time', 'lat', 'lon'), np.ones(shape))},
        coords=coords,
    )
    xf = xr.Dataset(
        {'CO': (('time', 'lat', 'lon'), np.ones(shape))},
        coords=coords,
    )
    datasets = iter([mf, cf, xf])
    monkeypatch.setattr(
        xr, 'open_dataset', lambda *args, **kwargs: next(datasets)
    )
    metaf = SimpleNamespace(
        variables={
            'longitude': np.array([0.0, 1.0]),
            'latitude': np.array([0.0, 1.0]),
        }
    )
    monkeypatch.setattr(
        options, 'getmetaf', lambda *args, **kwargs: metaf
    )
    sleeps = []
    monkeypatch.setattr(time, 'sleep', sleeps.append)
    monkeypatch.chdir(tmp_path)

    geoscf.download_window_opendap(
        'TEST',
        dates=['2024-01-01 00:00', '2024-01-01 01:00'],
        sleep=0,
        metvars=['zl'],
        chmvars=[],
        xgcvars=[],
    )

    assert sleeps == [0]
