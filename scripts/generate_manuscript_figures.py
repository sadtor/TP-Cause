#!/usr/bin/env python3
"""Generate deterministic, 300-DPI TP-Cause publication figures from one SHA-locked JSON."""
import argparse, hashlib, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
EXPECTED_SHA256="613cc1f329b286a9f0e988f286b38b791cb536a36db9fecc6aeca1724520443d"
PARTS=["Train","Validation","Test_1","Test_2","Partial_2026"]
EVALS=["Test_1","Test_2","Partial_2026"]
ARMS=["empirical_prior","multinomial_logistic","class_balanced_multinomial_logistic","balanced_logistic_prior_corrected","nonlinear_tree_ensemble"]
LABELS=["Empirical prior","Unweighted logistic","Class-balanced logistic","Balanced logistic + prior correction","Nonlinear tree ensemble"]
COLORS=["#777777","#1f77b4","#d62728","#9467bd","#2ca02c"]
def load_verified(path):
    raw=Path(path).read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    if digest!=EXPECTED_SHA256: raise ValueError(f"diagnostics SHA-256 mismatch: {digest}")
    d=json.loads(raw)
    required={"class_counts_and_proportions","temporal_class_prevalence_drift_vs_train","missingness_rate_drift","raw_missingness_audit","models","evaluation","validation_split_sensitivity","conformal_finite_sample_quantile_ceiling"}
    if not required.issubset(d): raise ValueError("missing diagnostics sections")
    if set(d["class_counts_and_proportions"])!=set(PARTS) or set(d["evaluation"])!=set(EVALS) or set(d["models"])!=set(ARMS): raise ValueError("partition/model schema mismatch")
    if d["bootstrap_replicates"]!=500 or d["validation_roles"]["probability_calibration_n"]!=196 or d["validation_roles"]["conformal_calibration_n"]!=181: raise ValueError("locked calibration/bootstrap design mismatch")
    if d["raw_missingness_audit"]["nonzero_field_count"]!=9 or sum(d["raw_missingness_audit"]["raw_blank_totals_by_field"].values())!=8885: raise ValueError("raw missingness lock mismatch")
    return d
def save(fig,path):
    fig.savefig(path,dpi=300,bbox_inches="tight",facecolor="white",metadata={"Software":"TP-Cause deterministic figure generator"}); plt.close(fig)
def fig1(d,o):
    f,(a,b)=plt.subplots(1,2,figsize=(15,6),gridspec_kw={"width_ratios":[1.25,1]}); x=np.arange(5)
    for i in range(8):
        y=[d["class_counts_and_proportions"][p]["classes"][f"C{i+1:02d}"]["proportion"] for p in PARTS]
        a.plot(x,y,marker="o",label=f"C{i+1:02d}")
    a.set_xticks(x,["Train","Validation","Test 1","Test 2","Partial 2026"]); a.set_ylim(0,.5); a.set_ylabel("Class prevalence"); a.grid(alpha=.25); a.set_title("(a) Eight-class prevalence")
    dr=d["temporal_class_prevalence_drift_vs_train"]
    note="\n".join(f"{p}: TV={dr[p]['total_variation_distance']:.3f}; JS={dr[p]['jensen_shannon_divergence_bits']:.3f} bits" for p in PARTS[1:])
    a.text(.02,.98,note,transform=a.transAxes,va="top",fontsize=8,bbox={"facecolor":"white","alpha":.85}); a.legend(ncol=4,fontsize=8,loc="lower center")
    totals=d["raw_missingness_audit"]["raw_blank_totals_by_field"]; fields=sorted(k for k,v in totals.items() if v>0)
    mat=[[100*d["missingness_rate_drift"][p]["delta_vs_train"][field] for p in PARTS] for field in fields]
    im=b.imshow(mat,aspect="auto",cmap="RdBu_r",vmin=-15,vmax=15); b.set_yticks(range(len(fields)),[z.replace("_"," ") for z in fields],fontsize=8); b.set_xticks(x,["Train","Validation","Test 1","Test 2","Partial 2026"],rotation=25,ha="right"); b.set_title("(b) Raw blank-rate drift vs Train (percentage points)"); f.colorbar(im,ax=b,label="Signed rate difference (pp)")
    f.suptitle("Temporal prevalence and raw feature-missingness drift"); f.text(.5,.01,"Partial_2026 is preliminary/unpooled; 8,885 field-level blank cells across 13 READY fields.",ha="center",fontsize=9); f.tight_layout(rect=[0,.04,1,.93]); save(f,o/"fig1_temporal_drift.png")
def fig2(d,o):
    keys=[("accuracy","Accuracy"),("balanced_accuracy","Balanced accuracy"),("macro_f1","Macro-F1"),("log_loss","Log-loss")]
    f,axs=plt.subplots(3,4,figsize=(17,11))
    for r,p in enumerate(EVALS):
      for c,(key,title) in enumerate(keys):
        ax=axs[r,c]
        for j,arm in enumerate(ARMS):
          m=d["evaluation"][p][arm]; v=m[key]; ci=m["bootstrap_95_ci"][key]; lo,hi=ci["lower_95"],ci["upper_95"]
          ax.errorbar(j,v,yerr=[[max(0,v-lo)],[max(0,hi-v)]],fmt="o",capsize=3,color=COLORS[j])
        ax.set_title(f"{p.replace('_',' ')} — {title}",fontsize=9); ax.set_xticks(range(5),["Prior","Logit","Balanced","Prior-corr.","Trees"],rotation=35,ha="right",fontsize=7); ax.grid(axis="y",alpha=.25)
    f.suptitle("Model and prior-correction sensitivity (500-bootstrap 95% CIs)"); f.text(.5,.01,"Partial_2026 (n=88) is preliminary and unpooled.",ha="center",fontsize=9); f.tight_layout(rect=[0,.04,1,.94]); save(f,o/"fig2_model_prior_sensitivity.png")
def fig3(d,o):
    f,axs=plt.subplots(2,2,figsize=(14,10))
    for r,p in enumerate(["Test_1","Test_2"]):
      ax=axs[r,0]; ax.plot([0,1],[0,1],"k--",label="Ideal")
      for j,arm in enumerate(ARMS):
        cal=d["evaluation"][p][arm]["calibration"]; bins=[z for z in cal["bins"] if z["count"] and z["mean_confidence"] is not None]
        ax.plot([z["mean_confidence"] for z in bins],[z["empirical_accuracy"] for z in bins],marker="o",color=COLORS[j],label=f"{LABELS[j]} ECE={cal['top_label_ece']:.3f}")
        for z in bins: ax.annotate(str(z["count"]),(z["mean_confidence"],z["empirical_accuracy"]),fontsize=6)
      ax.set(xlim=(0,1),ylim=(0,1),xlabel="Mean top-label confidence",ylabel="Empirical accuracy",title=f"{p} reliability"); ax.grid(alpha=.2); ax.legend(fontsize=6,loc="upper left")
      t=axs[r,1]
      for j,arm in enumerate(ARMS):
        z=d["models"][arm]["temperature_bootstrap_ci"]; v=z["estimate"]; lo,hi=z["bootstrap_95_ci"]; t.errorbar(v,j,xerr=[[v-lo],[hi-v]],fmt="o",capsize=4,color=COLORS[j])
      t.set_yticks(range(5),LABELS,fontsize=7); t.set_xlim(0,4); t.set_xlabel("T (95% bootstrap CI)"); t.set_title("Validation-fitted temperature (same fit)"); t.grid(axis="x",alpha=.2)
    f.suptitle("Top-label reliability and temperature uncertainty"); f.text(.5,.01,"Ten bins; labels show bin counts. ECE is point-estimate only (no ECE bootstrap CI available). T fitted on Validation probability-calibration n=196; 500 bootstrap replicates.",ha="center",fontsize=8); f.tight_layout(rect=[0,.05,1,.94]); save(f,o/"fig3_reliability_calibration.png")
def fig4(d,o):
    f,axs=plt.subplots(1,3,figsize=(16,5.5)); marks={"LAC":"o","APS":"s"}
    for ax,p in zip(axs,EVALS):
      for j,arm in enumerate(ARMS):
       for method in ["LAC","APS"]:
        for alpha in ["0.01","0.05","0.1"]:
         z=d["evaluation"][p][arm]["conformal"][method][alpha]; ax.scatter(z["mean_set_size"],z["marginal_coverage"],marker=marks[method],color=COLORS[j],s=38)
         ax.annotate(f"{method[0]}{alpha}",(z["mean_set_size"],z["marginal_coverage"]),fontsize=5,xytext=(2,2),textcoords="offset points")
      for y,ls in [(.99,":"),(.95,"--"),(.90,"-.")]: ax.axhline(y,color="black",linestyle=ls,linewidth=1)
      ax.set(xlim=(0,8.35),ylim=(.65,1.015),xlabel="Mean prediction-set size",title=p.replace("_"," ")); ax.grid(alpha=.2)
    axs[0].set_ylabel("Empirical marginal coverage")
    from matplotlib.lines import Line2D
    axs[0].legend(handles=[Line2D([0],[0],marker="o",color="black",linestyle="None",label="LAC"),Line2D([0],[0],marker="s",color="black",linestyle="None",label="APS")]+[Line2D([0],[0],marker="o",color=COLORS[j],linestyle="None",label=LABELS[j]) for j in range(5)],fontsize=6,loc="lower left")
    f.suptitle("Conformal coverage–efficiency trade-off"); f.text(.5,.01,"Conformal calibration n=181; at α=.01 k=181/181 (maximum order statistic). Partial_2026 is preliminary and under-coverage is observed.",ha="center",fontsize=8); f.tight_layout(rect=[0,.05,1,.92]); save(f,o/"fig4_conformal_coverage_efficiency.png")
def generate(d,out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    for fn in (fig1,fig2,fig3,fig4): fn(d,out)
    names=["fig1_temporal_drift.png","fig2_model_prior_sensitivity.png","fig3_reliability_calibration.png","fig4_conformal_coverage_efficiency.png"]
    for n in names:
      p=out/n
      if not p.is_file() or p.stat().st_size<10000: raise RuntimeError(f"missing/undersized figure: {n}")
    return names
def main():
    p=argparse.ArgumentParser(); p.add_argument("--diagnostics-json",required=True); p.add_argument("--output-dir",required=True); a=p.parse_args()
    d=load_verified(a.diagnostics_json); print("VERIFIED_SHA256",EXPECTED_SHA256)
    for n in generate(d,a.output_dir):
      q=Path(a.output_dir)/n; print(n,q.stat().st_size,hashlib.sha256(q.read_bytes()).hexdigest())
if __name__=="__main__": main()
