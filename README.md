<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Hridam Biswas. Machine learning that knows when it does not know. A Gaussian process fit whose uncertainty band widens where the data runs out.">
</picture>

Models tend to be most confident exactly where the evidence is thinnest. I work on making that honest, in medical imaging, clinical decision making, and the systems that run them.

Final year B.Tech in Computer Science at KIIT, with a minor in Quantum Computing. Previously at Dell Technologies, ISTA Austria, Dhamm.AI and Microsoft.

[Portfolio](https://hridambiswas.github.io) &nbsp;·&nbsp; [Google Scholar](https://scholar.google.com/citations?user=0Tg1nYYAAAAJ) &nbsp;·&nbsp; [LinkedIn](https://www.linkedin.com/in/hridam-biswas-22b0392a5/) &nbsp;·&nbsp; [Email](mailto:hridambiswas2005@gmail.com)

## Research

<table>
<tr>
<td width="50%" valign="top">

**[Q\*: where does a synthetic scan fail?](https://github.com/Hridambiswas/3D-DGGAN-QMap)**

Usual metrics give a generated CT one score. Q\* marks the exact voxels that are wrong, with a stated error rate. Co-author, under review.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/qstar-dark.svg">
  <img src="assets/qstar-light.svg" width="100%" alt="False alarms on clean volumes, before and with Q*. Liver 9.8% to 5.1%, spine 12.7% to 4.1%, brain 11.6% to 4.7%. Target 5%.">
</picture>

</td>
<td width="50%" valign="top">

**[Safer reinforcement learning for sepsis](https://github.com/Hridambiswas/safer-offline-rl-sepsis)**

A dosing policy that changes a clinician's dose only where patient data supports it, and says so when it cannot. First author, under review.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/sepsis-dark.svg">
  <img src="assets/sepsis-light.svg" width="100%" alt="Effective patients behind each estimate. At most 17 for 16 learned policies, 1,360 to 5,415 for certified deferral.">
</picture>

</td>
</tr>
</table>

### Smaller studies

<table>
<tr><td width="24%"><b><a href="https://github.com/Hridambiswas/line-cloud-maps">Where do line clouds leak?</a></b></td><td>Hiding a 3D map as random lines still leaks points. I found which ones, and a cheap fix that keeps localisation working on the one scene tested. Builds on Pablo Speciale and co-authors, CVPR 2019.</td></tr>
<tr><td width="24%"><b><a href="https://github.com/Hridambiswas/misconception-vs-slip">Misconception or slip?</a></b></td><td>When an AI plays a student, can it tell a careless slip from a real misunderstanding? Follows two papers from Mrinmaya Sachan and co-authors.</td></tr>
</table>

## Things I have built

<table>
<tr><td width="24%"><b><a href="https://github.com/Hridambiswas/helios">Helios</a></b></td><td>Six agents answer a question over your documents. One plans, one retrieves, one runs code, one writes, and two check the answer. LangGraph, FastAPI, React.</td></tr>
<tr><td width="24%"><b><a href="https://github.com/Hridambiswas/graph-kernel-injection">graph-kernel-injection</a></b></td><td>A PyTorch FX pass that finds attention in a model and swaps in a block sparse Triton kernel. 58 CPU tests pass, GPU benchmarks still to come.</td></tr>
<tr><td width="24%"><b><a href="https://github.com/Hridambiswas/XSAKE">XSAKE</a></b></td><td>Attention in JAX where each head gets its own sparsity, set by how spread out its attention is.</td></tr>
<tr><td width="24%"><b><a href="https://github.com/Hridambiswas/iron-sentry">Iron-Sentry</a></b></td><td>A pairs trading bot for Indian stocks with drawdown limits, a watchdog and Telegram alerts. Paper trading only.</td></tr>
<tr><td width="24%"><b><a href="https://github.com/Hridambiswas/creditsense">CreditSense</a></b></td><td>Default prediction on 32,416 loan records, ROC AUC 0.929, with a small scoring API.</td></tr>
</table>

**Mostly used:** Python, PyTorch, JAX, FastAPI, LangGraph, Docker, PostgreSQL, Azure

<sub>The curve at the top is a real Gaussian process fit, and both charts use numbers from the linked repositories. All of it is drawn by <a href="assets/make_assets.py">one script</a>.</sub>
