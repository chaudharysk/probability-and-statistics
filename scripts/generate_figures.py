"""Generate original textbook figures without network access.

Run from any directory: python scripts/generate_figures.py
All simulations use dedicated seeds so edits to one figure do not alter another.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
import numpy as np
from scipy import stats
from scipy.special import expit
import qrcode


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)

INK = "#253746"
TEAL = "#217c80"
BLUE = "#426f9f"
AMBER = "#cf7b32"
PALE = "#dceeed"
GRID = "#e6ebef"
RED = "#ac5353"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.titlesize": 12,
    "axes.titleweight": "medium",
    "axes.labelsize": 10.5,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.edgecolor": "#a4b1bb",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "xtick.color": INK,
    "ytick.color": INK,
    "grid.color": GRID,
    "grid.linewidth": .8,
    "axes.axisbelow": True,
    "legend.frameon": False,
    "legend.fontsize": 9,
    "lines.linewidth": 2,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


def canvas(rows=1, cols=1, width=7.2, height=3.7, **kwargs):
    return plt.subplots(rows, cols, figsize=(width, height),
                        layout="constrained", **kwargs)


def save(fig, name):
    path = OUT / name
    fig.savefig(path, dpi=160, bbox_inches="tight", pad_inches=.14)
    plt.close(fig)
    print(f"  {path.name}")


def model_and_data():
    rng = np.random.default_rng(100)
    x = rng.normal(3, 1.1, 1200)
    g = np.linspace(-1.5, 7.5, 400)
    fig, ax = canvas(width=7.8, height=3.4)
    ax.grid(axis="y")
    ax.hist(x, bins=np.linspace(-1.5, 7.5, 37), density=True,
            color=TEAL, alpha=.4, edgecolor="white", label="Observed sample")
    ax.plot(g, stats.norm.pdf(g, 3, 1.1), color=INK, label="Population model")
    ax.axvline(3, ls="--", lw=1.3, color=AMBER, label="Population mean")
    ax.set(xlabel="Measurement", ylabel="Density", ylim=(0, .42))
    ax.legend(loc="upper right")
    save(fig, "00-model-and-data.png")


def event_operations():
    fig, ax = canvas(width=6.8, height=3.5)
    ax.add_patch(Rectangle((0, 0), 8, 4, facecolor="#f5f8fa",
                           edgecolor=INK, linewidth=1.4))
    for center, color in [((3, 2), TEAL), ((5, 2), BLUE)]:
        ax.add_patch(Circle(center, 1.52, facecolor=color, alpha=.31,
                            edgecolor=color, linewidth=2))
        ax.add_patch(Circle(center, 1.52, fill=False,
                            edgecolor=color, linewidth=1.6))
    ax.text(.25, 3.72, r"$\Omega$  sample space", va="top", fontsize=12)
    ax.text(2.35, 2.0, r"$A\setminus B$", ha="center", fontsize=12)
    ax.text(4, 2.0, r"$A\cap B$", ha="center", fontsize=12, weight="bold")
    ax.text(5.65, 2.0, r"$B\setminus A$", ha="center", fontsize=12)
    ax.text(4, .18, r"$(A\cup B)^c$", ha="center", va="bottom", fontsize=11)
    ax.set(xlim=(-.25, 8.25), ylim=(-.25, 4.25), aspect="equal")
    ax.axis("off")
    save(fig, "01-event-operations.png")


def bayes_update():
    prior = np.array([.55, .30, .15])
    weight = prior*np.array([.03, .09, .20])
    posterior = weight/weight.sum()
    fig, ax = canvas()
    k = np.arange(3)
    for a, values, color, name in [
        (-.19, prior, BLUE, "Before delay (prior)"),
        (.19, posterior, TEAL, "After delay (posterior)"),
    ]:
        bars = ax.bar(k+a, values, width=.35, color=color, label=name)
        ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    ax.set(xticks=k, xticklabels=["Route A", "Route B", "Route C"],
           ylabel="Probability", ylim=(0, .73))
    ax.grid(axis="y")
    ax.legend(loc="upper right")
    save(fig, "02-bayes-update.png")


def pmf_cdf():
    k = np.arange(4)
    p = np.array([.60, .25, .10, .05])
    fig, axes = canvas(1, 2, width=8, height=3.3)
    ax = axes[0]
    bars = ax.bar(k, p, color=TEAL, width=.58)
    ax.bar_label(bars, fmt="%.2f", padding=3, fontsize=9)
    ax.set(title="Probability mass function", xlabel="Number of retries",
           ylabel="Probability", xticks=k, ylim=(0,.72))
    ax.grid(axis="y")
    ax = axes[1]
    edges = np.r_[-.6, k, 3.6]
    levels = np.r_[0, np.cumsum(p), 1]
    ax.step(edges, levels, where="post", color=BLUE)
    ax.scatter(k,np.cumsum(p), color=BLUE, zorder=4, s=23)
    ax.scatter(k,np.r_[0,np.cumsum(p)[:-1]], facecolors="white",
               edgecolors=BLUE, zorder=4, s=23)
    ax.set(title="Cumulative distribution", xlabel="Number of retries",
           ylabel=r"$F_X(x)$", xticks=k, ylim=(-.04,1.08))
    ax.grid(axis="y")
    save(fig, "03-pmf-cdf.png")


def density_cdf():
    g = np.linspace(0,2,201)
    fig, axes = canvas(1, 2, width=8, height=3.4)
    ax = axes[0]
    ax.plot(g,g/2,color=TEAL)
    ax.plot([-.25,0],[0,0],color=TEAL)
    ax.plot([2,2.25],[0,0],color=TEAL)
    ax.vlines(2,0,1,ls=":",color=TEAL)
    region = np.linspace(1,1.5,101)
    ax.fill_between(region,region/2,color=AMBER,alpha=.55,label="Probability = 0.3125")
    ax.set(title="Density",xlabel="Time",ylabel=r"$f_X(x)$",xlim=(-.2,2.2),ylim=(0,1.15))
    ax.legend(loc="upper left")
    ax.grid(axis="y")
    ax = axes[1]
    x = np.linspace(-.3,2.3,300)
    ax.plot(x,np.clip(x,0,2)**2/4,color=BLUE)
    ax.scatter([1,1.5],[.25,.5625],color=AMBER,s=30,zorder=3)
    ax.vlines([1,1.5],0,[.25,.5625],ls=":",color=AMBER)
    ax.set(title="Cumulative distribution",xlabel="Time",ylabel=r"$F_X(x)$",
           xlim=(-.2,2.2),ylim=(0,1.07))
    ax.grid(axis="y")
    save(fig, "04-density-cdf.png")


def joint_support():
    fig, axes = canvas(1,3,width=9,height=3.35)
    ax = axes[0]
    ax.add_patch(Polygon([(0,0),(1,0),(1,1)],facecolor=PALE,
                         edgecolor=TEAL,linewidth=1.8))
    ax.plot([0,1],[0,1],color=TEAL,ls="--")
    ax.text(.69,.23,r"$f(x,y)=2$",ha="center")
    ax.set(title="Joint support",xlabel="x",ylabel="y",xlim=(0,1.03),ylim=(0,1.03),
           aspect="equal",xticks=[0,.5,1],yticks=[0,.5,1])
    g = np.linspace(0,1,150)
    for ax, v, title, xlabel, ylabel in [
        (axes[1],2*g,"Marginal of X","x",r"$f_X(x)$"),
        (axes[2],2*(1-g),"Marginal of Y","y",r"$f_Y(y)$"),
    ]:
        ax.fill_between(g,v,color=PALE)
        ax.plot(g,v,color=TEAL)
        ax.set(title=title,xlabel=xlabel,ylabel=ylabel,xlim=(0,1),ylim=(0,2.15),
               xticks=[0,.5,1])
        ax.grid(axis="y")
    save(fig,"05-joint-support.png")


def zero_correlation():
    rng = np.random.default_rng(105)
    x = rng.uniform(-1,1,1200)
    fig,ax = canvas(width=6.7,height=3.7)
    ax.grid()
    ax.scatter(x,x*x,color=TEAL,s=10,alpha=.28,edgecolors="none")
    g = np.linspace(-1,1,201)
    ax.plot(g,g*g,color=INK,label=r"$Y=X^2$")
    ax.set(xlabel="X",ylabel="Y",title="Dependent, even though population correlation is zero",
           xlim=(-1.08,1.08),ylim=(-.03,1.07))
    ax.legend(loc="upper center")
    save(fig,"05-zero-correlation.png")


def gaussian_ellipses():
    g = np.linspace(-3.2,3.2,230)
    x,y = np.meshgrid(g,g)
    pos = np.stack([x,y],axis=-1)
    fig,axes = canvas(1,2,width=8,height=3.7)
    for ax,rho,color in zip(axes,[.75,-.75],[TEAL,BLUE]):
        z = stats.multivariate_normal.pdf(pos,mean=[0,0],cov=[[1,rho],[rho,1]])
        ax.contourf(x,y,z,levels=[.015,.035,.07,.12,.19,.25],cmap="Blues",alpha=.72)
        ax.contour(x,y,z,levels=[.015,.035,.07,.12,.19],colors=color,linewidths=1.25)
        ax.axhline(0,color="#8b98a2",lw=.8)
        ax.axvline(0,color="#8b98a2",lw=.8)
        ax.set(title=fr"Correlation $\rho={rho}$",xlabel="X",ylabel="Y",aspect="equal",
               xlim=(-3.2,3.2),ylim=(-3.2,3.2))
    save(fig,"06-gaussian-ellipses.png")


def transformations():
    fig,axes = canvas(1,2,width=8.1,height=3.45)
    x = np.linspace(-3.8,3.8,301)
    ax = axes[0]
    ax.plot(x,stats.norm.pdf(x),color=BLUE)
    for l,r in [(-1.6,-1.15),(1.15,1.6)]:
        v = np.linspace(l,r,100)
        ax.fill_between(v,stats.norm.pdf(v),color=AMBER,alpha=.7)
    ax.set(title="Before: standard normal",xlabel="z",ylabel="Density",ylim=(0,.43))
    ax.grid(axis="y")
    y = np.linspace(.01,7,450)
    ax = axes[1]
    ax.plot(y,stats.chi2.pdf(y,1),color=TEAL)
    v = np.linspace(1.15**2,1.6**2,100)
    ax.fill_between(v,stats.chi2.pdf(v,1),color=AMBER,alpha=.7,
                    label="Same total probability")
    ax.set(title=r"After: $Y=Z^2$",xlabel="y",ylabel="Density",
           xlim=(0,7),ylim=(0,1.6))
    ax.legend(loc="upper right")
    ax.grid(axis="y")
    save(fig,"07-transformations.png")


def mgf():
    t = np.linspace(-1.1,.91,400)
    fig,ax = canvas()
    ax.grid()
    ax.plot(t,.6+.4*np.exp(t),color=BLUE,label="Bernoulli(0.4)")
    ax.plot(t,np.exp(t*t/2),color=INK,label="Standard normal")
    ax.plot(t,1/(1-t),color=TEAL,label="Exponential(1)")
    ax.scatter(0,1,color=AMBER,s=42,zorder=5)
    ax.set(xlabel="t",ylabel=r"$M_X(t)$",xlim=(-1.1,.92),ylim=(0,7))
    ax.axvline(0,color="#a4b1bb",ls=":")
    ax.legend(loc="upper left")
    save(fig,"08-mgf.png")


def convergence():
    rng = np.random.default_rng(109)
    n = np.arange(1,3001)
    means = np.cumsum(rng.exponential(size=(8,n.size)),axis=1)/n
    fig,ax = canvas()
    ax.grid()
    ax.plot(n,means.T,color=BLUE,alpha=.37,linewidth=1)
    ax.axhline(1,color=INK,ls="--",label="Population mean")
    ax.plot(n,1+1/np.sqrt(n),color=AMBER,ls=":",label="± one standard error")
    ax.plot(n,1-1/np.sqrt(n),color=AMBER,ls=":")
    ax.set(xscale="log",xlabel="Sample size (log scale)",ylabel="Running sample mean",
           ylim=(0,3))
    ax.legend(loc="upper right")
    save(fig,"09-convergence.png")


def clt():
    rng = np.random.default_rng(110)
    fig,axes = canvas(1,3,width=9,height=3.2,sharey=True)
    g = np.linspace(-3.5,4,300)
    for ax,n in zip(axes,[2,10,100]):
        z = (rng.gamma(n,1,30_000)/n-1)*np.sqrt(n)
        ax.hist(z,bins=np.linspace(-4.5,7,90),density=True,color=TEAL,
                alpha=.5,edgecolor="white",linewidth=.25)
        ax.plot(g,stats.norm.pdf(g),color=INK)
        ax.set(title=f"n = {n}",xlabel="Standardized mean",xlim=(-3.5,4),ylim=(0,.51))
        ax.grid(axis="y")
    axes[0].set_ylabel("Density")
    save(fig,"09-clt.png")


def sampling_distributions():
    fig,axes = canvas(1,2,width=8.3,height=3.45)
    g = np.linspace(-4,4,400)
    ax=axes[0]
    ax.plot(g,stats.norm.pdf(g),color=BLUE,label="Individual (SD 1)")
    ax.plot(g,stats.norm.pdf(g,scale=.5),color=TEAL,label="Mean of 4 (SE 0.5)")
    ax.set(title="Sampling changes uncertainty",xlabel="Value",ylabel="Density")
    ax.legend()
    ax.grid(axis="y")
    ax=axes[1]
    ax.plot(g,stats.norm.pdf(g),color=INK,label="Normal")
    ax.plot(g,stats.t.pdf(g,3),color=AMBER,ls="--",label="Student t, 3 df")
    ax.plot(g,stats.t.pdf(g,12),color=TEAL,ls=":",label="Student t, 12 df")
    ax.set(title="Studentization changes the tails",xlabel="Standardized value",ylabel="Density")
    ax.legend()
    ax.grid(axis="y")
    save(fig,"10-sampling-distributions.png")


def likelihood():
    n,s=5,15
    g=np.linspace(.15,8,400)
    ell=s*np.log(g)-n*g
    relative=ell-(s*np.log(s/n)-s)
    fig,axes=canvas(1,2,width=8.2,height=3.4)
    for ax,v,title,ylabel in [
        (axes[0],np.exp(relative),"Relative likelihood",r"$L(\lambda)/L(\hat\lambda)$"),
        (axes[1],relative,"Relative log-likelihood",r"$\ell(\lambda)-\ell(\hat\lambda)$")
    ]:
        ax.plot(g,v,color=TEAL)
        ax.axvline(3,color=AMBER,ls="--",label=r"MLE $\hat\lambda=3$")
        ax.set(title=title,xlabel="Candidate Poisson rate",ylabel=ylabel,xlim=(0,8))
        ax.legend(loc="upper right")
        ax.grid(axis="y")
    save(fig,"11-likelihood.png")


def confidence_coverage():
    rng=np.random.default_rng(112)
    n=12
    k=40
    x=rng.normal(5,2,(k,n))
    m=x.mean(axis=1)
    h=stats.t.ppf(.975,n-1)*x.std(axis=1,ddof=1)/np.sqrt(n)
    cover=abs(m-5)<=h
    fig,ax=canvas(width=7.1,height=4.9)
    ax.axvline(5,color=INK,ls="--",label="True mean = 5")
    for j in range(k):
        c=TEAL if cover[j] else RED
        ax.hlines(j,m[j]-h[j],m[j]+h[j],color=c,lw=1.8)
        ax.scatter(m[j],j,color=c,s=13,zorder=3)
    ax.plot([],[],color=TEAL,label="Covers mean")
    ax.plot([],[],color=RED,label="Misses mean")
    ax.set(xlabel="Population mean estimates and intervals",ylabel="Repeated sample",
           title=f"{cover.sum()} of {k} intervals cover the true mean",
           ylim=(-1,k),yticks=[0,9,19,29,39],yticklabels=[1,10,20,30,40])
    ax.grid(axis="x")
    ax.legend(loc="upper right")
    save(fig,"12-confidence-coverage.png")


def power():
    fig,ax=canvas()
    d=np.linspace(-.25,.9,350)
    c=stats.norm.ppf(.95)
    ax.grid()
    for n,color in zip([10,25,100],[BLUE,TEAL,INK]):
        ax.plot(d,stats.norm.sf(c-np.sqrt(n)*d),color=color,label=f"n = {n}")
    ax.axhline(.05,color=AMBER,ls=":",label="Null rejection rate = 0.05")
    ax.axhline(.8,color="#a4b1bb",ls="--",lw=1,label="80% power")
    ax.set(xlabel=r"True standardized shift $\delta/\sigma$",ylabel="Probability of rejection",
           ylim=(0,1.02))
    ax.legend(loc="lower right",ncol=2)
    save(fig,"13-test-power.png")


def posterior():
    g=np.linspace(.001,.999,500)
    fig,ax=canvas()
    ax.grid(axis="y")
    ax.plot(g,stats.beta.pdf(g,3,3),color=BLUE,ls="--",label="Prior: Beta(3, 3)")
    ax.plot(g,stats.beta.pdf(g,19,7),color=TEAL,label="16 of 20 successes")
    ax.plot(g,stats.beta.pdf(g,83,23),color=INK,label="80 of 100 successes")
    ax.set(xlabel="Success probability p",ylabel="Density",xlim=(0,1))
    ax.legend(loc="upper left")
    save(fig,"14-posterior.png")


def markov():
    t=np.arange(13)
    fig,ax=canvas()
    ax.grid()
    for b,c,label in [(0,BLUE,"Initially ready"),(1,TEAL,"Initially busy"),(.7,AMBER,"70% busy initially")]:
        ax.plot(t,.4+(b-.4)*.5**t,"o-",color=c,label=label,markersize=4)
    ax.axhline(.4,ls="--",color=INK,label="Stationary probability = 0.4")
    ax.set(xlabel="Transitions",ylabel="Probability of busy state",
           xticks=t[::2],ylim=(-.03,1.04))
    ax.legend(loc="upper right")
    save(fig,"15-markov-convergence.png")


def regression():
    rng=np.random.default_rng(116)
    n=30
    x=np.linspace(0,5,n)
    y=1+2*x+rng.normal(0,1,n)
    X=np.column_stack([np.ones(n),x])
    b=np.linalg.lstsq(X,y,rcond=None)[0]
    residual=y-X@b
    s=np.sqrt(residual@residual/(n-2))
    g=np.linspace(0,5,220)
    G=np.column_stack([np.ones(g.size),g])
    m=G@b
    h=np.einsum("ij,ji->i",G,np.linalg.solve(X.T@X,G.T))
    t=stats.t.ppf(.975,n-2)
    fig,ax=canvas(width=7.5,height=4)
    ax.fill_between(g,m-t*s*np.sqrt(1+h),m+t*s*np.sqrt(1+h),
                    color=BLUE,alpha=.14,label="95% prediction interval")
    ax.fill_between(g,m-t*s*np.sqrt(h),m+t*s*np.sqrt(h),
                    color=TEAL,alpha=.28,label="95% mean interval")
    ax.vlines(x[:9],X[:9]@b,y[:9],color=AMBER,alpha=.8,lw=1.0)
    ax.scatter(x,y,color=BLUE,edgecolors="white",linewidth=.5,s=29,zorder=3,label="Observations")
    ax.plot(g,m,color=INK,label="Least-squares fit")
    ax.set(xlabel="Predictor",ylabel="Response",xlim=(0,5))
    ax.legend(loc="upper left",ncol=2)
    ax.grid(axis="y")
    save(fig,"16-regression.png")


def logistic():
    z=np.linspace(-6,6,400)
    fig,ax=canvas()
    ax.grid()
    ax.plot(z,expit(z),color=TEAL,label=r"$\sigma(z)=1/(1+e^{-z})$")
    ax.axhline(.5,color=INK,ls="--",lw=1.1,label="Decision threshold 0.5")
    ax.axvline(0,color=AMBER,ls=":",lw=1.4)
    ax.scatter([0],[.5],color=AMBER,s=35,zorder=3)
    ax.set(xlabel=r"Linear predictor $z=x^\top\beta$",ylabel="Conditional success probability",
           ylim=(-.03,1.03))
    ax.legend(loc="lower right")
    save(fig,"16-logistic.png")


def support_qr():
    """A standards-compliant, high-contrast QR with a full four-module quiet zone."""
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,
                      box_size=12, border=4)
    qr.add_data("https://buymeacoffee.com/appliedai")
    qr.make(fit=True)
    target = OUT / "support" / "buy-me-a-coffee.png"
    target.parent.mkdir(exist_ok=True)
    image = qr.make_image(fill_color="#253746", back_color="white").get_image()
    image.convert("RGB").save(target, optimize=True)
    print(f"  support/{target.name}")


if __name__ == "__main__":
    for generate in [
        model_and_data, event_operations, bayes_update, pmf_cdf, density_cdf,
        joint_support, zero_correlation, gaussian_ellipses, transformations,
        mgf, convergence, clt, sampling_distributions, likelihood,
        confidence_coverage, power, posterior, markov, regression, logistic,
    ]:
        generate()
    support_qr()
    print("Generated 20 original figures and 1 support QR code.")
