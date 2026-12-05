#!/usr/bin/env python3
"""Regenerate Rev4 figures from SHA-verified Phase C/MDM artifacts."""
from __future__ import annotations
import argparse,csv,hashlib,io,json,zipfile
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
FIXED_DATE=datetime(2026,12,5,tzinfo=timezone.utc)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
EXPECTED={"c1_zip":"ffe88e999dce136774da5618c93b79555fcada8ad0a696a9833c678f77341ddc","c2_zip":"8fd3f41153049338ff40f57f7f355804bc7ebe85a1d8ff0d31bccdc9124b1442","c3_zip":"775ec20075b8ff79e27678ab70a3bd7b86409effc03ba18bcfd573b9c3e12976","c1_json":"6b361c1cd7dc137c6b6e38001fe9306f5bf50ab087faf18cc3627f391ec6881a","model_upgrade_v1_2_json":"1dcefc1e897fb105bd9a095e1d2b953b2f91ea9efaa0b4697c6b7e1039f9c00c","mdm_primary_set_a":"f25f1779a6d5f7034bc63c389efd94b0cfafb32fd70e3e2a96bd8bb1400d70de","mdm_quality_report":"72d406d989757f0f6a54f86ed4ad2c80fa91c159d6a220e48946f6690985e2de","c2_json":"d21a66adf252a23e585595b0c8e73980524f7e38e56d51a17c7317008788ac72","c3_json":"588beb3f83699dbbb07e5f7542168df5e5df8c67582fe9e95e4112116b914d93"}
PARTS=["Train","Validation","Test_1","Test_2","Partial_2026"]
FIELDS=["CLASS_LOCATION_TYPE","FEDERAL","LOCATION_TYPE","MOP_PSIG","OFFSHORE_COUNTY_NAME","OFFSHORE_STATE_ABBREVIATION","OFF_WATER_DEPTH","ONSHORE_STATE_ABBREVIATION","PIPE_FACILITY_TYPE","PIR_RADIUS","PRESSURE_RESTRICTION_IND","WATER_DEPTH"]
MODELS=["catboost","random_forest"]; LABEL={"catboost":"CatBoost","random_forest":"Random Forest"}
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":8.5,"axes.titlesize":9,"axes.labelsize":8,"xtick.labelsize":7.5,"ytick.labelsize":7.5,"legend.fontsize":7.5,"pdf.fonttype":42,"ps.fonttype":42,"axes.spines.top":False,"axes.spines.right":False})
def digest(b): return hashlib.sha256(b).hexdigest()
def zopen(path,key):
 b=Path(path).read_bytes()
 if digest(b)!=EXPECTED[key]: raise ValueError(f"{key} ZIP digest mismatch: {digest(b)}")
 return zipfile.ZipFile(io.BytesIO(b))
def member(z,path,key=None):
 b=z.read(path)
 if key and digest(b)!=EXPECTED[key]: raise ValueError(f"{path} digest mismatch: {digest(b)}")
 return b
def inputs(a):
 z1,z2,z3=zopen(a.c1_zip,"c1_zip"),zopen(a.c2_zip,"c2_zip"),zopen(a.c3_zip,"c3_zip")
 c1=json.loads(member(z1,"layer3_results/layer3_c1_nested_selection_v1_3.json","c1_json"))
 m12=json.loads(member(z1,"layer3_results/layer3_model_upgrade_v1_2.json","model_upgrade_v1_2_json"))
 c2=json.loads(member(z2,"layer3_results/layer3_c2_shap_stability_v1_4.json","c2_json"))
 c3=json.loads(member(z3,"layer3_c3_aci_delayed_feedback_v1_5.json","c3_json"))
 mdm=json.loads(member(z1,"layer2_mdm_v1_1/mdm_quality_report.json","mdm_quality_report"))
 raw=member(z1,"layer2_mdm_v1_1/mdm_primary_set_a.csv","mdm_primary_set_a")
 rows=list(csv.DictReader(io.TextIOWrapper(io.BytesIO(raw),encoding="utf-8-sig",newline="")))
 if len(rows)!=2071 or len({r["REPORT_NUMBER"] for r in rows})!=2071: raise ValueError("MDM row identity mismatch")
 if c3["aci"]["configuration_count"]!=320 or c3["data"]["target_stream_rows"]!=709: raise ValueError("C3 contract mismatch")
 return c1,m12,c2,c3,mdm,rows
def fig1(mdm,rows,out):
 cnt={p:Counter(r["CAUSE_ID"] for r in rows if r["PARTITION"]==p) for p in PARTS}; ns={p:sum(cnt[p].values()) for p in PARTS}; x=np.arange(5)
 fig=plt.figure(figsize=(14.2,5.6)); gs=fig.add_gridspec(2,2,width_ratios=[1.08,1],height_ratios=[1.15,.85],wspace=.32,hspace=.38)
 ax=fig.add_subplot(gs[:,0])
 for i in range(1,9): ax.plot(x,[cnt[p][f"C{i:02d}"]/ns[p] for p in PARTS],marker="o",lw=1.5,ms=3.5,label=f"C{i:02d}")
 ax.set_xticks(x,["Train","Validation","Test 1","Test 2","Partial 2026*"]); ax.set_ylabel("Class prevalence"); ax.set_ylim(0,.5); ax.grid(axis="y",alpha=.25); ax.set_title("A. Eight-class CAUSE prevalence",loc="left",fontweight="bold")
 ax.legend(ncol=4,frameon=False,loc="upper center",bbox_to_anchor=(.5,-.10)); ax.text(.02,.98,"Partition sizes: "+", ".join(f"{p} {ns[p]}" for p in PARTS),transform=ax.transAxes,va="top",fontsize=7.2)
 a=fig.add_subplot(gs[0,1]); b=fig.add_subplot(gs[1,1],sharex=a); structural=[]; eligible=[]; gate=[]
 for p in PARTS:
  q=mdm["sidecar_state_counts_by_partition"][p]; structural.append(sum(q[f]["STRUCTURAL_NOT_APPLICABLE"] for f in FIELDS)); eligible.append(sum(q[f]["ELIGIBLE_BUT_BLANK"] for f in FIELDS)); gate.append(sum(q[f]["GATE_UNKNOWN_PARENT"] for f in FIELDS))
 a.bar(x,structural,width=.62); a.set_ylabel("Cells (count)"); a.set_xticks(x,["Train","Val.","Test 1","Test 2","2026*"]); a.set_title("B1. Structural N/A cells (linear count scale)",loc="left",fontweight="bold"); a.grid(axis="y",alpha=.25); a.tick_params(axis="x",labelbottom=False)
 w=.34; b.bar(x-w/2,eligible,w,label="Eligible but blank"); b.bar(x+w/2,gate,w,label="Gate-unknown parent"); b.set_ylabel("Cells (count; separate scale)"); b.set_xticks(x,["Train","Val.","Test 1","Test 2","2026*"]); b.set_title("B2. Low-frequency blank states (separate scale)",loc="left",fontweight="bold"); b.grid(axis="y",alpha=.25); b.set_ylim(0,max(gate+eligible)+8); b.legend(frameon=False,ncol=2,loc="upper left")
 fig.text(.53,.012,"12 predictive fields only; totals: 8,589 structural N/A, 6 eligible-but-blank, and 59 gate-unknown-parent cells. Partial_2026 is incomplete and unpooled.",fontsize=7.5); fig.subplots_adjust(left=.07,right=.98,top=.95,bottom=.15)
 fig.savefig(out/"fig1_temporal_drift.pdf",bbox_inches="tight",metadata={"Title":"Temporal CAUSE prevalence and missingness-state composition","Creator":"TP-Cause Rev4 deterministic figure generator","CreationDate":FIXED_DATE,"ModDate":FIXED_DATE}); plt.close(fig)
def fig2(c1,m12,out):
 rank=c1["top2_selection_rule"]["full_ranking"]; labels=[r["display_name"] for r in rank]; ll=[r["log_loss"] for r in rank]; mf=[r["macro_f1"] for r in rank]; ba=[r["balanced_accuracy"] for r in rank]
 fig=plt.figure(figsize=(14.2,6.4)); gs=fig.add_gridspec(2,2,height_ratios=[.9,1.1],wspace=.28,hspace=.42); a=fig.add_subplot(gs[0,0]); yy=np.arange(5)[::-1]; a.barh(yy,ll,color="#4472C4",height=.58); a.set_yticks(yy,labels); a.set_xlabel("Nested Outer OOF log-loss (lower is better)"); a.set_title("A. Primary selection metric (n=371)",loc="left",fontweight="bold"); a.grid(axis="x",alpha=.25)
 for y,v in zip(yy,ll): a.text(v+.012,y,f"{v:.4f}",va="center",fontsize=7.5)
 b=fig.add_subplot(gs[0,1]); xx=np.arange(5); w=.36; b.bar(xx-w/2,mf,w,label="Macro-F1",color="#4472C4"); b.bar(xx+w/2,ba,w,label="Balanced accuracy",color="#ED7D31"); b.set_xticks(xx,["CB","RF","XGB","LGBM","Logit"]); b.set_ylim(0,.42); b.set_ylabel("Score"); b.set_title("B. Secondary selection metrics",loc="left",fontweight="bold"); b.grid(axis="y",alpha=.25); b.legend(frameon=False)
 x=np.arange(3); parts=["Test_1","Test_2","Partial_2026"]
 for ax,metric,title in [(fig.add_subplot(gs[1,0]),"log_loss","C1. Log-loss"),(fig.add_subplot(gs[1,1]),"macro_f1","C2. Macro-F1")]:
  for model,color in [("catboost","#4472C4"),("random_forest","#C00000")]:
   vals=[m12["evaluation"][p][model]["unweighted_temperature_scaled"][metric] for p in parts]; ax.plot(x[:2],vals[:2],marker="o",lw=1.7,color=color,label=LABEL[model]); ax.plot(x[1:],vals[1:],marker="o",lw=1.7,ls="--",color=color)
  ax.axvline(1.5,color="0.45",ls=":",lw=1); ax.set_xticks(x,["Test 1","Test 2","Partial 2026*"]); ax.set_title(title,loc="left",fontweight="bold"); ax.grid(axis="y",alpha=.25); ax.legend(frameon=False)
 fig.axes[2].set_ylabel("Log-loss"); fig.axes[3].set_ylabel("Macro-F1"); fig.text(.5,.015,"Solid segments: Test_1 to Test_2. Dashed segment: separate incomplete Partial_2026 slice (n=88); not a continuous annual trend.",ha="center",fontsize=8); fig.subplots_adjust(left=.09,right=.98,top=.96,bottom=.13)
 fig.savefig(out/"fig2_model_selection_temporal_evaluation.pdf",bbox_inches="tight",metadata={"Title":"Nested model selection and temporal evaluation","Creator":"TP-Cause Rev4 deterministic figure generator","CreationDate":FIXED_DATE,"ModDate":FIXED_DATE}); plt.close(fig)
def fig3(c1,out):
 data=c1["ece"]["partitions"]["Nested_Outer_OOF_2015_2017"]; fig,axs=plt.subplots(1,2,figsize=(13,5.2),sharex=True,sharey=True)
 for ax,model,color in zip(axs,MODELS,["#4472C4","#C00000"]):
  obj=data[model]["post_calibration"]; bins=[z for z in obj["bins"] if z["count"]>0 and z["mean_confidence"] is not None]; ax.plot([0,1],[0,1],color="0.35",ls="--",lw=1,label="Ideal"); ax.plot([z["mean_confidence"] for z in bins],[z["accuracy"] for z in bins],marker="o",lw=1.7,color=color,label=LABEL[model])
  for z in bins: ax.annotate(str(z["count"]),(z["mean_confidence"],z["accuracy"]),xytext=(8,-15) if z["accuracy"]>=.95 else (3,3),textcoords="offset points",fontsize=7)
  ax.set_xlim(0,1); ax.set_ylim(0,1.06); ax.set_yticks(np.linspace(0,1,6)); ax.set_xlabel("Mean top-label confidence"); ax.grid(alpha=.22); ax.set_title(f"{LABEL[model]} — ECE {obj['ece']:.6f}",loc="left",fontweight="bold"); ax.legend(frameon=False,loc="lower right")
 axs[0].set_ylabel("Empirical accuracy"); fig.text(.5,.015,"Ten equal-width bins; only populated bins are plotted and labels show bin counts. ECE is a point estimate on 371 Nested Outer OOF predictions.",ha="center",fontsize=7.7); fig.subplots_adjust(left=.08,right=.98,top=.91,bottom=.17,wspace=.16)
 fig.savefig(out/"fig3_nested_oof_reliability.pdf",bbox_inches="tight",metadata={"Title":"Nested Outer OOF top-label reliability","Creator":"TP-Cause Rev4 deterministic figure generator","CreationDate":FIXED_DATE,"ModDate":FIXED_DATE}); plt.close(fig)
def fig4(c3,out):
 cs=[c for c in c3["aci"]["configurations"] if c["gamma"]==.05 and c["delay_kind"]=="calendar_day" and c["delay"]==180]; cs=sorted(cs,key=lambda c:(0 if c["model"]=="catboost" else 1,0 if c["score"]=="LAC" else 1,-c["alpha"]))
 labels=[f"{'CB' if c['model']=='catboost' else 'RF'} {c['score']} {c['alpha']:.2f}" for c in cs]; cont=[c["partial_2026_continuous_stream"] for c in cs]; diag=c3["aci"]["partial_2026_within_partition_reset_diagnostic"]; reset=[]
 for c in cs: reset.append(diag[c["model"]][c["score"]][str(c["alpha"])][str(c["gamma"])]["calendar_day:180"]["metrics"])
 fig,axs=plt.subplots(1,3,figsize=(14.2,5.2)); x=np.arange(8); w=.36
 for ax,(key,title,ylim) in zip(axs,[("coverage","Coverage",(0,1.03)),("mean_set_size","Mean set size",(0,8.4)),("full_rate","Full-set rate",(0,1.03))]):
  ax.bar(x-w/2,[m[key] for m in cont],w,label="Continuous stream",color="#4472C4"); ax.bar(x+w/2,[m[key] for m in reset],w,label="Within-partition reset",color="#ED7D31"); ax.set_title(title,loc="left",fontweight="bold"); ax.set_ylim(*ylim); ax.set_xticks(x,labels,rotation=45,ha="right",fontsize=7.3); ax.grid(axis="y",alpha=.22)
 axs[0].set_ylabel("Empirical proportion"); axs[1].set_ylabel("Classes per prediction set"); axs[2].set_ylabel("Empirical proportion"); h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc="lower center",ncol=2,frameon=False,bbox_to_anchor=(.5,.015)); fig.text(.5,.105,"Partial_2026 (n=88); γ=0.05; calendar delay Δ=180 days. Reset is a diagnostic comparison, not a causal intervention.",ha="center",fontsize=7.5); fig.subplots_adjust(left=.06,right=.99,top=.94,bottom=.30,wspace=.24)
 fig.savefig(out/"fig4_aci_delayed_feedback.pdf",bbox_inches="tight",metadata={"Title":"Delayed-feedback ACI continuous versus reset diagnostic","Creator":"TP-Cause Rev4 deterministic figure generator","CreationDate":FIXED_DATE,"ModDate":FIXED_DATE}); plt.close(fig)
def fig5(c2,out):
 predictors=[r["predictor"] for r in c2["train_oof_513"]["catboost"]["predictor_global_ranking"]]; ranks={}
 for m in MODELS:
  ranks[f"{LABEL[m]} Train OOF"]={r["predictor"]:r["rank"] for r in c2["train_oof_513"][m]["predictor_global_ranking"]}
  ranks[f"{LABEL[m]} Validation"]={r["predictor"]:r["rank"] for r in c2["full_train_model_evaluations"][m]["Validation_probability_eval_196"]["predictor_global_ranking"]}
  ranks[f"{LABEL[m]} fold mean"]={p:v["mean_rank"] for p,v in c2["temporal_model_refit_stability"]["by_model"][m]["predictor_rank_summary"].items()}
 cols=["CatBoost Train OOF","Random Forest Train OOF","CatBoost Validation","Random Forest Validation","CatBoost fold mean","Random Forest fold mean"]; mat=np.array([[ranks[col][p] for col in cols] for p in predictors],float)
 fig,ax=plt.subplots(figsize=(14.2,6.2)); im=ax.imshow(mat,aspect="auto",cmap="RdYlGn_r",vmin=1,vmax=12); ax.set_xticks(np.arange(6),cols,rotation=22,ha="right"); ax.set_yticks(np.arange(12),[p.replace("_"," ") for p in predictors]); ax.set_title("Rank scale: 1 = highest grouped importance; 12 = lowest",loc="left",fontsize=9,fontweight="bold",pad=12)
 for i in range(12):
  for j in range(6): ax.text(j,i,f"{mat[i,j]:.2f}" if j>=4 else f"{int(mat[i,j])}",ha="center",va="center",fontsize=7.2,color="black")
 cb=fig.colorbar(im,ax=ax,pad=.02); cb.set_label("Rank (lower is higher importance)"); fig.text(.5,.012,"Train OOF n=513; Validation probability evaluation n=196; fold means summarize temporal Train folds. Rank comparison only; SHAP magnitudes are not compared across output spaces.",ha="center",fontsize=7.4); fig.subplots_adjust(left=.22,right=.94,top=.91,bottom=.22)
 fig.savefig(out/"fig5_shap_rank_stability.pdf",bbox_inches="tight",metadata={"Title":"Grouped TreeSHAP predictor-rank stability","Creator":"TP-Cause Rev4 deterministic figure generator","CreationDate":FIXED_DATE,"ModDate":FIXED_DATE}); plt.close(fig)
def main():
 p=argparse.ArgumentParser(); p.add_argument("--c1-zip",required=True); p.add_argument("--c2-zip",required=True); p.add_argument("--c3-zip",required=True); p.add_argument("--output-dir",required=True); p.add_argument("--manifest"); a=p.parse_args()
 out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True); c1,m12,c2,c3,mdm,rows=inputs(a); fig1(mdm,rows,out); fig2(c1,m12,out); fig3(c1,out); fig4(c3,out); fig5(c2,out)
 names=["fig1_temporal_drift.pdf","fig2_model_selection_temporal_evaluation.pdf","fig3_nested_oof_reliability.pdf","fig4_aci_delayed_feedback.pdf","fig5_shap_rank_stability.pdf"]; result={}
 for name in names:
  f=out/name
  if not f.exists() or f.stat().st_size<5000: raise RuntimeError(f"missing/undersized figure: {name}")
  result[name]={"bytes":f.stat().st_size,"sha256":digest(f.read_bytes())}
 (out/"rev4_figure_hashes.json").write_text(json.dumps({"inputs":EXPECTED,"figures":result},indent=2)+"\n")
 if a.manifest:
  mp=Path(a.manifest); text=mp.read_text(); start=text.index("## 5. Publication-figure file digests"); end=text.index("## 6. Repository and release locations",start)
  rows="\n".join(f"| {chr(96)}{name}{chr(96)} | {chr(96)}{meta['sha256']}{chr(96)} |" for name,meta in result.items())
  sec=("## 5. Publication-figure file digests\n\n| Figure file | SHA-256 |\n|---|---|\n"+rows+"\n\n**Figure verification note.** On 2026-12-05, the five publication figures were regenerated from the SHA-256-verified C1, C2, and C3 GitHub Actions artifacts listed in Section 3. The generator verifies the artifact ZIP digests and the primary JSON/MDM input-member digests before plotting. The figure-file digests above were computed from the generated PDF byte streams.\n\n")
  mp.write_text(text[:start]+sec+text[end:])
 for name,v in result.items(): print(name,v["bytes"],v["sha256"])
if __name__=="__main__": main()
