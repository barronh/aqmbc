def test_exprpaths():
    from os.path import exists
    from ..exprlib import exprpaths
    paths = exprpaths(['gcnc_airmolden.expr'], prefix='gc')
    assert exists(paths[0])
    try:
        paths = exprpaths(['gcnc_airmolden.notit'], prefix='gc')
        raise IOError('Error was not raised')
    except KeyError:
        pass


def test_avail():
    from ..exprlib import avail
    assert len(avail()) > 0


def test_geoscf_cracmm2_oa_mapping():
    """Ensure that both POA and SOA contributions are retained."""
    import numpy as np
    import PseudoNetCDF as pnc
    from ..exprlib import exprpaths

    f = pnc.PseudoNetCDFFile()
    f.createDimension('x', 3)

    species = [
        'dst1', 'dst2', 'dst3', 'dst4',
        'sala', 'salc', 'bcpi', 'bcpo',
        'ocpi', 'ocpo', 'nh4', 'nit', 'nits',
        'so4', 'so4s', 'msa',
        'isoa1', 'isoa2', 'isoa3',
        'tsoa0', 'tsoa1', 'tsoa2', 'tsoa3',
        'asoan', 'asoa1', 'asoa2', 'asoa3',
        'airdens'
    ]

    for name in species:
        var = f.createVariable(name, 'd', ('x',))
        var[:] = 0.0

    # POA only, SOA only, and combined contributions
    f.variables['ocpi'][:] = [1e-9, 0.0, 2e-9]
    f.variables['asoan'][:] = [0.0, 1e-10, 2e-10]
    f.variables['dst1'][:] = [1e-9, 0.0, 2e-9]
    f.variables['airdens'][:] = [1.2, 1.1, 1.0]

    paths = exprpaths(
        ['geoscf_cracmm2aero.expr'], prefix='cf'
    )

    with open(paths[0]) as mapping:
        result = f.eval(mapping.read())

    ocpi = np.asarray(f.variables['ocpi'][:])
    asoan = np.asarray(f.variables['asoan'][:])
    dst1 = np.asarray(f.variables['dst1'][:])
    airdens = np.asarray(f.variables['airdens'][:])

    poa = (
        2.17 * (
            0.999 * ocpi * 0.012
            + 0.5 * 0.01075 * dst1 * 0.029
        )
        * airdens / 0.0289628 * 1e9
    )

    soa = (
        asoan * 0.15
        * airdens / 0.0289628 * 1e9
    )

    expected = poa + soa
    actual = np.asarray(
        result.variables['AROCN2OXY8J'][:]
    )

    np.testing.assert_allclose(
        actual, expected, rtol=1e-6, atol=1e-12
    )

    assert (
        result.variables['AROCN2OXY8J'].units.strip()
        == 'micrograms/m**3'
    )
