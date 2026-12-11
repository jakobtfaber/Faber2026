# Method review disposition

Read independent review `method-review.txt` (policy load confirmed).

Accepted: correct clipped-annulus centering; report pixel scale and beam sampling; flag insufficient held-out sample, zero-variance boundary, and small-sample variance uncertainty; report reference centroid. Catalog units were checked against the NVSS documentation before measurement.

Before field offsets were measured, adopt absolute standardized residual >3 as a gross-inconsistency alarm only. Absence of this alarm does not establish calibrated predictive coverage. No chi-square p-value is used: validation residuals share the fitted correction, the errors are approximate, and fitted scatter is uncertain.

Do not adopt reviewer's unsupported universal one-arcsecond lower floor, assertion that background-based errors must be lower bounds, or prescription that inserting an asymptotic variance upper bound produces a valid predictive standard deviation. Those claims do not follow generally. Maximum-likelihood fit remains a labeled diagnostic, with a restricted-likelihood sensitivity calculation and variance support profile. Four reference sources cannot resolve variance precisely; a zero estimate is not evidence of zero scatter. No uncertainty will be promoted solely by passing this small held-out test.
