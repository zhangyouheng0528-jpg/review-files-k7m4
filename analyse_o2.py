"""Source-specific secondary analysis of published O2 candidate times.

Associations are operational time-window links, not independent signal
identification. No raw strain analysis or sensitivity estimation is performed.
"""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import csv
import hashlib
import json
import math
import sys
import argparse

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--raw-dir', type=Path, default=HERE/'inputs')
parser.add_argument('--outdir', type=Path, required=True)
args = parser.parse_args()
RAW = args.raw_dir.resolve()
OUT = args.outdir.resolve()
if OUT.exists() and any(OUT.iterdir()):
    parser.error('Output directory must be new or empty; existing results are preserved.')
OUT.mkdir(parents=True, exist_ok=True)
manifest = json.loads((HERE/'input_manifest.json').read_text(encoding='utf-8'))
for item in manifest['files']:
    source = RAW/item['name']
    if hashlib.sha256(source.read_bytes()).hexdigest() != item['sha256']:
        raise ValueError('Input checksum differs: '+item['name'])

def gps_from_published_utc(date, clock):
    value = datetime.fromisoformat(date + 'T' + clock).replace(tzinfo=timezone.utc)
    # GPS-UTC offsets for the only two periods present in this O2 inventory.
    # No leap-second timestamp itself is present. Rounded UTC values are
    # associated with a 0.15 s window, not treated as exact event times.
    assert datetime(2016, 11, 1, tzinfo=timezone.utc) <= value < datetime(2018, 1, 1, tzinfo=timezone.utc)
    offset = 17 if value.year == 2016 else 18
    return (value - datetime(1980, 1, 6, tzinfo=timezone.utc)).total_seconds() + offset

external = [
    ('GW170104','I',1167559936.582,'>0.99',85.1,104.3),
    ('GW170809','I',1186302519.740,'>0.99',40.5,113.0),
    ('GW170814','I',1186741861.519,'>0.99',90.2,170.0),
    ('GW170818','I',1187058327.075,'not estimated',19.4,95.1),
    ('GW170729','I',1185389807.311,'>0.99',62.1,53.6),
    ('GW170823','I',1187529256.500,'>0.99',46.0,90.7),
    ('GW170121','II',1169069154.565,'>0.99',29.4,89.7),
    ('GW170304','II',1172680691.356,'0.985',24.9,55.9),
    ('GW170727','II',1185152688.019,'0.98',25.4,53.5),
    ('GW170425','II',1177134832.178,'0.77',28.6,37.5),
    ('GW170202','II',1170079035.715,'0.68',26.5,41.7),
    ('GW170403','II',1175295989.221,'0.56',31.3,31.0),
    ('S1','III',1172487817.477,'0.45',48.6,19.1),
    ('S2','III',1170914187.455,'0.28',20.4,41.4),
    ('S3','III',1172449151.468,'0.18',29.5,32.4),
    ('S4','III',1174138338.385,'0.17',37.1,28.4),
    ('S5','III',1171863216.108,'0.125',46.5,21.6),
    ('S6','III',1187176593.222,'0.12',20.3,42.0),
    ('S7','III',1182674889.044,'0.12',34.1,28.7),
    ('S8','III',1171410777.200,'0.11',40.8,21.0),
]
# GWTC-1 Tables I and II supply FARs; Table IV supplies probabilities.
# Complete O2 subset; printed values and bounds are transcribed, not fitted.
official = [
    ('GW170104','2017-01-04','10:11:58.6','I','<1.37e-5','<1e-7','1','1'),
    ('GW170608','2017-06-08','02:01:16.5','I','<3.09e-4','<1e-7','1','1'),
    ('GW170729','2017-07-29','18:56:29.3','I','1.36','0.18','0.52','0.98'),
    ('GW170809','2017-08-09','08:28:21.8','I','1.45e-4','<1e-7','1','1'),
    ('GW170814','2017-08-14','10:30:43.5','I','<1.25e-5','<1e-7','1','1'),
    ('GW170817','2017-08-17','12:41:04.4','I','<1.25e-5','<1e-7','1','1'),
    ('GW170818','2017-08-18','02:25:09.1','I','','4.20e-5','','1'),
    ('GW170823','2017-08-23','13:13:58.5','I','<3.29e-5','<1e-7','1','1'),
    ('161202','2016-12-02','03:53:44.9','II','','6.00','','0.034'),
    ('161217','2016-12-17','07:16:24.4','II','','10.12','','0.018'),
    ('170208','2017-02-08','10:39:25.8','II','','11.18','','0.02'),
    ('170219','2017-02-19','14:04:09.0','II','','6.26','','0.02'),
    ('170405','2017-04-05','11:04:52.7','II','','4.55','','0.004'),
    ('170412','2017-04-12','15:56:39.0','II','','8.22','','0.06'),
    ('170423','2017-04-23','12:10:45.0','II','','6.47','','0.086'),
    ('170616','2017-06-16','19:47:20.8','II','1.94','','<<0.5',''),
    ('170630','2017-06-30','16:17:07.8','II','','10.46','','0.02'),
    ('170705','2017-07-05','08:45:16.3','II','','10.97','','0.012'),
    ('170720','2017-07-20','22:44:31.8','II','','10.75','','0.0097'),
]
rows = {}
for order, (name, table, gps, prob, h2, l2) in enumerate(external):
    rows[name] = {'candidate': name, 'figure_order': order, 'external_table': table,
                  'reference_gps': gps, 'time_definition': 'Hanford linear-free',
                  'window_s': 0.05, 'external_pastro': prob,
                  'external_snr_h1': math.sqrt(h2), 'external_snr_l1': math.sqrt(l2),
                  'external_status': 'probability not estimated' if prob == 'not estimated' else 'reported',
                  'figure_include': True, 'gwtc1_table': ''}
for name, date, clock, table, pfar, gfar, pp, gp in official:
    rounded_gps = gps_from_published_utc(date, clock)
    if name not in rows:
        rows[name] = {'candidate': name, 'figure_order': '', 'external_table': '',
                      'reference_gps': rounded_gps, 'time_definition': 'rounded GWTC-1 UTC',
                      'window_s': 0.15, 'external_pastro': '', 'external_snr_h1': '',
                      'external_snr_l1': '', 'external_status': 'not reported in external tables',
                      'figure_include': False}
    rows[name].update({'gwtc1_table': table, 'published_utc': date+'T'+clock,
                      'published_utc_gps': rounded_gps,
                      'pycbc_published_far': pfar, 'gstlal_published_far': gfar,
                      'pycbc_published_pastro': pp, 'gstlal_published_pastro': gp})
rows['GW170608']['external_status'] = 'Hanford segment absent from external bulk-data search'
rows['GW170817']['external_status'] = 'BNS outside external BBH result scope'
assert len(rows) == 33

datasets = {}
for run in ('O2', 'GW170608'):
    for pipeline in ('pycbc', 'gstlal'):
        path = RAW / f'{run}_triggers_{pipeline}.hdf5'
        with h5py.File(path, 'r') as f:
            datasets[(run, pipeline)] = {k: f[k][...] for k in f}

audit = []
for row in rows.values():
    run = 'GW170608' if row['candidate'] == 'GW170608' else 'O2'
    for pipeline in ('pycbc', 'gstlal'):
        d = datasets[(run, pipeline)]
        h_delta = d['h1_end_time'] - row['reference_gps']
        l_delta = d['l1_end_time'] - row['reference_gps']
        delta = np.where(np.isfinite(h_delta), h_delta, l_delta)
        finite = np.isfinite(delta)
        distance = np.where(finite, abs(delta), np.inf)
        indices = np.flatnonzero(distance <= row['window_s'])
        row[f'{pipeline}_nearby_count'] = len(indices)
        row[f'{pipeline}_status'] = 'time-associated entry' if len(indices) == 1 else 'no entry in window' if len(indices) == 0 else 'multiple entries'
        assert len(indices) <= 1, (row['candidate'], pipeline, indices)
        row[f'{pipeline}_file'] = f'{run}_triggers_{pipeline}.hdf5'
        if len(indices):
            i = int(indices[0])
            row[f'{pipeline}_index'] = i
            row[f'{pipeline}_delta_s'] = float(delta[i])
            row[f'{pipeline}_reference_detector'] = 'H1' if np.isfinite(h_delta[i]) else 'L1'
            for key in ('false_alarm_rate','h1_end_time','l1_end_time','v1_end_time','h1_snr','l1_snr','v1_snr','mass1','mass2'):
                if key in d:
                    row[f'{pipeline}_{key}'] = float(d[key][i]) if np.isfinite(d[key][i]) else ''
            if np.isfinite(h_delta[i]) and np.isfinite(l_delta[i]):
                row[f'{pipeline}_h1_l1_time_gap_s'] = float(abs(h_delta[i]-l_delta[i]))
        if row['figure_include']:
            for width in (0.02, 0.05, 0.1, 0.5, 1.0):
                audit.append({'candidate': row['candidate'], 'pipeline': pipeline,
                              'window_s': width, 'count': int((distance <= width).sum())})

def csv_out(name, data):
    keys = list(dict.fromkeys(k for row in data for k in row))
    with (OUT / name).open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(data)

all_rows = list(rows.values())
figure_rows = [r for r in all_rows if r['figure_include']]
csv_out('candidate_inventory.csv', all_rows)
csv_out('figure1_source.csv', figure_rows)
csv_out('association_window_check.csv', audit)

# Validate rounded-catalogue association against the name-linked external
# times and every numerically published official FAR, allowing publication
# rounding (bounds are checked as bounds rather than point estimates).
published_checks = []
for r in all_rows:
    for p in ('pycbc', 'gstlal'):
        expected = r.get(f'{p}_published_far', '')
        if not expected:
            continue
        actual = r.get(f'{p}_false_alarm_rate')
        assert actual is not None, (r['candidate'], p, 'published but no nearby trigger')
        printed = Decimal(expected.lstrip('<'))
        rounding_half_unit = Decimal(5).scaleb(printed.as_tuple().exponent - 1)
        released = Decimal(str(actual))
        if expected.startswith('<'):
            ok = released <= printed + rounding_half_unit
        else:
            ok = abs(released - printed) <= rounding_half_unit
        published_checks.append({'candidate':r['candidate'],'pipeline':p,
                                 'published_far':expected,'file_far':actual,
                                 'rounding_half_unit':str(rounding_half_unit),
                                 'agrees_with_published_value_or_bound':ok,
                                 'source_table':'GWTC-1 Table '+r['gwtc1_table']})
assert all(x['agrees_with_published_value_or_bound'] for x in published_checks), published_checks
csv_out('published_value_crosscheck.csv', published_checks)

# Recover the two presentation inventories from the same declared inputs.
probability_rows = []
for r in sorted((r for r in figure_rows if r.get('gwtc1_table') == 'I'), key=lambda r:r['candidate']):
    external_value = r['external_pastro']
    probability_rows.append({
        'candidate':r['candidate'],
        'pycbc_published_pastro':r['pycbc_published_pastro'],
        'pycbc_status':'reported' if r['pycbc_published_pastro'] else 'not reported',
        'gstlal_published_pastro':r['gstlal_published_pastro'],
        'gstlal_status':'reported' if r['gstlal_published_pastro'] else 'not reported',
        'external_published_pastro':'' if external_value=='not estimated' else external_value,
        'external_status':'not estimated' if external_value=='not estimated' else 'reported lower bound' if external_value.startswith('>') else 'reported',
        'official_source':'Abbott et al. 2019, Table IV',
        'external_source':'Venumadhav et al. 2020, Table I'})
csv_out('previously_catalogued_probability_comparison.csv', probability_rows)
raw_rows=[]
for item in manifest['files']:
    source=RAW/item['name']
    with h5py.File(source,'r') as f:
        n=len(f['false_alarm_rate'])
        for key in ('h1_end_time','l1_end_time','mass1','mass2'):
            assert len(f[key])==n,(item['name'],key)
    raw_rows.append({'file':item['name'],'row_count':n,'counted_dataset':'false_alarm_rate',
                     'bytes':source.stat().st_size,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
                     'source_record':manifest['source_record']})
csv_out('raw_file_inventory.csv', raw_rows)

new = [r for r in figure_rows if r['external_table'] == 'II']
summary = {
    'inventory_candidates':len(all_rows), 'external_table_rows':len(figure_rows),
    'official_O2_catalogue_rows':sum(bool(r['gwtc1_table']) for r in all_rows),
    'shared_named_rows':sum(bool(r['gwtc1_table']) and bool(r['external_table']) for r in all_rows),
    'figure_groups':{k:sum(r['external_table']==k for r in figure_rows) for k in ('I','II','III')},
    'time_association_windows_s':{'external_linear_free':0.05,'rounded_UTC':0.15},
    'external_group_counts':{k:{p:sum(r[f'{p}_nearby_count'] for r in figure_rows if r['external_table']==k) for p in ('pycbc','gstlal')} for k in ('I','II','III')},
    'all_external_associations_stable_20ms_to_1s':all(len({a['count'] for a in audit if a['candidate']==r['candidate'] and a['pipeline']==p})==1 for r in figure_rows for p in ('pycbc','gstlal')),
    'published_far_checks':len(published_checks),
    'published_far_checks_passed':all(x['agrees_with_published_value_or_bound'] for x in published_checks),
    'new_candidate_gstlal_far_min_max':[min(r['gstlal_false_alarm_rate'] for r in new),max(r['gstlal_false_alarm_rate'] for r in new)],
    'new_candidate_gstlal_all_above_catalogue_far_cut':all(r['gstlal_false_alarm_rate']>365.25/30 for r in new),
    'maximum_external_association_offset_s':max(abs(r[f'{p}_delta_s']) for r in figure_rows for p in ('pycbc','gstlal') if r[f'{p}_nearby_count']),
    'software':{'python':sys.version.split()[0],'numpy':np.__version__,'h5py':h5py.__version__},
    'limits':['Time-window association, not an independent event detection.','Complete published-table inventory, not a sample for estimating detection efficiency.','Source-specific FAR and p_astro are not interchangeable or independent observations.'],
}
(OUT / 'analysis_summary.json').write_text(json.dumps(summary,indent=2), encoding='utf-8')
print(json.dumps(summary,indent=2))
