"""Plot the complete 20-row external candidate series with source-specific scales."""
from pathlib import Path
import csv
import json
import argparse
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.transforms import blended_transform_factory

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--input',type=Path,required=True)
parser.add_argument('--outdir',type=Path,required=True)
args=parser.parse_args()
OUT=args.outdir.resolve()
if OUT.exists() and any(OUT.iterdir()):
    parser.error('Output directory must be new or empty; existing figures are preserved.')
OUT.mkdir(parents=True,exist_ok=True)
rows=list(csv.DictReader(args.input.open(encoding='utf-8-sig')))
assert len(rows) == 20
assert [r['candidate'] for r in rows[-8:]] == [f'S{i}' for i in range(1,9)]
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','DejaVu Sans'],
                     'font.size':8,'axes.labelsize':8,'xtick.labelsize':7.5,
                     'ytick.labelsize':8,'axes.spines.top':False,'axes.spines.right':False,
                     'axes.linewidth':0.6,'pdf.fonttype':42,'svg.fonttype':'none',
                     'legend.frameon':False})
fig, axes = plt.subplots(1,2,figsize=(180/25.4,190/25.4),sharey=True)
fig.subplots_adjust(left=0.205,right=0.97,bottom=0.12,top=0.88,wspace=0.39)
ys = np.array([i + (0 if i<6 else 1.2 if i<12 else 2.4) for i in range(20)])
colors={'pycbc':'#0072B2','gstlal':'#D55E00'}
markers={'pycbc':'o','gstlal':'s'}
ax=axes[0]
ax.set_xscale('log')
ax.set_xlim(5e-6,2e5)
ax.set_xticks([1e-5,1e-3,1e-1,1e1,1e3,1e5])
ax.set_xticklabels(['0.00001','0.001','0.1','10','1,000','100,000'],rotation=40,ha='right',rotation_mode='anchor')
ax.axvline(365.25/30,color='#888888',lw=0.8,ls=(0,(3,3)),zorder=1)
ax.set_xlabel('False-alarm rate per year\n(lower values indicate rarer noise)',labelpad=7)
for i,r in enumerate(rows):
    missing=[]
    for pipeline,offset in [('pycbc',-0.13),('gstlal',0.13)]:
        val=r.get(f'{pipeline}_false_alarm_rate','')
        if val:
            far=float(val)
            assert far>0
            clipped=far<1e-5
            ax.plot(max(far,1e-5),ys[i]+offset,marker='<' if clipped else markers[pipeline],
                    color=colors[pipeline],ms=4.4,linestyle='none',zorder=3)
        else:
            missing.append('P' if pipeline=='pycbc' else 'G')
    if missing:
        ax.text(1.035,ys[i],'/'.join(missing),transform=blended_transform_factory(ax.transAxes,ax.transData),
                va='center',ha='left',fontsize=7,color='#666666',clip_on=False)
ax.text(1.035,1.01,'Absent',transform=ax.transAxes,ha='left',va='bottom',fontsize=7,color='#666666')
ax.set_yticks(ys)
ax.set_yticklabels([r['candidate'] for r in rows])
ax.tick_params(axis='y',length=0,pad=7)
ax.legend(handles=[Line2D([],[],color=colors[p],marker=markers[p],linestyle='none',markersize=4.5,
                          label='PyCBC' if p=='pycbc' else 'GstLAL') for p in ('pycbc','gstlal')],
          loc='lower left',bbox_to_anchor=(-0.02,1.025),ncol=2,fontsize=7.5,columnspacing=1.3,handletextpad=0.4)

ax=axes[1]
ax.set_xlim(0,1.07)
ax.set_xticks([0,.25,.5,.75,1])
ax.set_xticklabels(['0','0.25','0.50','0.75','1.00'])
ax.axvline(.5,color='#888888',lw=.8,ls=(0,(3,3)),zorder=1)
for i,r in enumerate(rows):
    val=r['external_pastro']
    if val=='not estimated':
        ax.text(.03,ys[i],'Not estimated',ha='left',va='center',fontsize=7.5,color='#666666')
    else:
        lower=val.startswith('>')
        value=float(val.lstrip('>'))
        ax.plot(value,ys[i],marker='>' if lower else 'o',ms=4.6,color='#333333',linestyle='none',zorder=3)
ax.set_xlabel('Published astrophysical probability\n(external analysis)',labelpad=7)
ax.tick_params(axis='y',left=False,labelleft=False)

for a,letter,title in zip(axes,['a','b'],['Released search outputs','External candidate assessments']):
    a.set_ylim(22.4,-2.3)
    a.text(0,1.13,letter,transform=a.transAxes,fontweight='bold',fontsize=10,ha='left',va='bottom')
    a.text(.085,1.13,title,transform=a.transAxes,fontsize=8.3,ha='left',va='bottom')
    for line in [5.7,12.9]:
        a.axhline(line,color='#dddddd',lw=.6,zorder=0)

for label,y in [('Previously cataloged',-1.35),('Additional candidates',6.2),('Subthreshold candidates',13.4)]:
    axes[0].text(.02,y,label,transform=blended_transform_factory(axes[0].transAxes,axes[0].transData),
                 ha='left',va='center',fontsize=7.5,fontstyle='italic',color='#555555')

fig.canvas.draw()
assert np.isclose(axes[0].get_position().height, axes[1].get_position().height)
stem=OUT/'figure1_o2_candidate_assessments'
fig.savefig(stem.with_suffix('.pdf'))
fig.savefig(stem.with_suffix('.svg'))
fig.savefig(stem.with_suffix('.png'),dpi=300)
(OUT/'figure1_plot_metadata.json').write_text(json.dumps({'n_rows':20,'dimensions_mm':[180,190],
  'far_display_floor_per_year':1e-5,'far_display_floor_semantics':'left markers show values below plotted range',
  'source_lower_bounds':'right markers in probability panel show >0.99',
  'absent_labels':'P = no PyCBC entry in the time window; G = no GstLAL entry',
  'no_error_bars':'Source point estimates or bounds; no independently estimated sampling intervals.',
  'main_figure_exclusions':'13 other inventory rows lack an external table entry; retained in complete source table.',
  'matplotlib':matplotlib.__version__},indent=2),encoding='utf-8')
print(stem.with_suffix('.png'))
