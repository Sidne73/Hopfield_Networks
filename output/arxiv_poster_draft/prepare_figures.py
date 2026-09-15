"""Publication figures and numerical tables, derived directly from frozen CSVs."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / 'generic_two_memory_balanced_unbounded_temperature/results'
FIGURES = HERE / 'figures'
FIGURES.mkdir(exist_ok=True)

def read(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

data = read(SOURCE / 'poster_summary.csv')
controls = read(SOURCE / 'control_schedules.csv')
ns = [4, 6, 8, 10, 12]
def row(n, protocol, family, noise):
    return next(r for r in data if int(r['n_qubits']) == n and r['protocol'] == protocol and r['input_family'] == family and float(r['noise_value']) == noise)

plt.rcParams.update({'font.family':'serif', 'font.size':10, 'axes.labelsize':10,
    'axes.titlesize':10, 'legend.fontsize':8.5, 'axes.spines.top':False,
    'axes.spines.right':False, 'pdf.fonttype':42, 'savefig.dpi':250})
colors = {'input':'#8c8c8c', 'baseline':'#bc654a', 'optimized':'#196b80'}
def save(fig, name):
    fig.savefig(FIGURES / (name+'.pdf'), bbox_inches='tight')
    fig.savefig(FIGURES / (name+'.png'), bbox_inches='tight')
    plt.close(fig)

fig, axs = plt.subplots(1,2,figsize=(7.05,2.7),sharey=True,layout='constrained')
for ax,q in zip(axs,[.1,.2]):
    ax.plot(ns,[float(row(n,'optimized','independent_q',q)['initial_target_fidelity']) for n in ns], 'o:', color=colors['input'],label='Input')
    for p,label,style in [('baseline','Reference control','s--'),('optimized','Poster schedule','o-')]:
        ax.plot(ns,[float(row(n,p,'independent_q',q)['final_target_fidelity']) for n in ns],style,color=colors[p],label=label)
    ax.set(title=rf'$q={q:.2f}$',xlabel='Number of qubits $N$',xticks=ns,ylim=(0,1.03))
    ax.grid(alpha=.18)
axs[0].set_ylabel('Target fidelity')
axs[0].legend(loc='lower left')
save(fig,'retrieval_scaling')

fig, axs = plt.subplots(1,2,figsize=(7.05,2.7),sharey=True,layout='constrained')
for ax,radius in zip(axs,[1,2]):
    for p,label,style in [('baseline','Reference control','s--'),('optimized','Poster schedule','o-')]:
        ax.plot(ns,[float(row(n,p,'exact_r',radius)['final_target_fidelity']) for n in ns],style,color=colors[p],label=label)
    ax.axhline(.5,color='.65',lw=.7,ls=':')
    ax.set(title=rf'Exact radius $r={radius}$',xlabel='Number of qubits $N$',xticks=ns,ylim=(0,1.03))
    ax.grid(alpha=.18)
axs[0].set_ylabel('Final target fidelity')
axs[1].legend(loc='lower right')
save(fig,'exact_radius')

fig,axs=plt.subplots(1,2,figsize=(7.05,2.8),layout='constrained')
styles=['-','--','-.',':',(0,(4,1,1,1))]
palette=plt.cm.viridis(np.linspace(.05,.85,5))
for n,color,style in zip(ns,palette,styles):
    subset=[r for r in controls if int(r['n_qubits'])==n]
    for ax,key in zip(axs,['T','K']):
        ax.plot([float(r['time']) for r in subset],[float(r[key]) for r in subset],marker='o',ms=3,color=color,ls=style,label=rf'$N={n}$')
for ax in axs:
    ax.set_xlabel(r'Time $\Gamma t$')
    ax.grid(alpha=.18)
axs[0].set_ylabel(r'Temperature $T/\Gamma$')
axs[1].set_ylabel(r'Parity coupling $K/\Gamma$')
axs[0].legend(ncol=2,frameon=False)
save(fig,'controls')

fig,axs=plt.subplots(1,3,figsize=(7.05,2.6),sharey=True,layout='constrained')
for ax,p,title in zip(axs,['input','baseline','optimized'],['Input cue','Reference control','Poster schedule']):
    correct=[];wrong=[];leak=[]
    for n in ns:
        r=row(n,'optimized' if p=='input' else p,'independent_q',.2)
        c=float(r['initial_target_fidelity']) if p=='input' else float(r['final_target_fidelity'])
        w=2*.2**(n//2)*.8**(n//2) if p=='input' else float(r['final_competing_fidelity'])
        correct.append(c);wrong.append(w);leak.append(1-c-w)
    ax.bar(ns,correct,width=1.25,color='#196b80',label='Correct')
    ax.bar(ns,wrong,bottom=correct,width=1.25,color='#bc654a',label='Wrong')
    ax.bar(ns,leak,bottom=np.array(correct)+wrong,width=1.25,color='#d8d8d8',label='Leakage')
    ax.set(title=title,xticks=ns,xlabel='$N$',ylim=(0,1.03))
axs[0].set_ylabel('Probability at $q=0.20$')
axs[1].legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.3),frameon=False)
save(fig,'confusion_leakage')

qs=[0,.05,.1,.15,.2,.25,.3,.4]
matrix=np.array([[float(row(n,'optimized','independent_q',q)['final_target_fidelity']) for q in qs] for n in ns])
fig,ax=plt.subplots(figsize=(7.05,2.6),layout='constrained')
im=ax.imshow(matrix,origin='lower',aspect='auto',vmin=.5,vmax=1,cmap='viridis')
for i in range(5):
    for j in range(8):
        ax.text(j,i,f'{matrix[i,j]:.3f}',ha='center',va='center',color='black' if matrix[i,j]>.8 else 'white',fontsize=8)
ax.set(xticks=range(8),xticklabels=[f'{q:.2f}' for q in qs],yticks=range(5),yticklabels=ns,xlabel='Independent flip probability $q$',ylabel='Qubits $N$')
fig.colorbar(im,ax=ax,label='Final target fidelity')
save(fig,'noise_map')

lines=[]
for n in ns:
    r=row(n,'optimized','independent_q',.2); b=row(n,'baseline','independent_q',.2)
    f=float(r['final_target_fidelity']); base=float(b['final_target_fidelity'])
    lines.append(f"{n} & {float(r['initial_target_fidelity']):.6f} & {base:.6f} & {f:.6f} & {f-base:+.6f} & {float(r['final_competing_fidelity']):.6f} \\\\")
(HERE/'scaling_rows.tex').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Generated five figures from poster CSVs and the scaling table.')
