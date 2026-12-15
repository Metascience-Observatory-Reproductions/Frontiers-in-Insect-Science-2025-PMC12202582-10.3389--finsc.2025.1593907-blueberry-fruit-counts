# Search for the two-decimal fractions behind Sheet 2's "Affected parts" (= Total parts x fraction)
# in R's default streams.  Run:  Rscript rate_search.R
d <- read.csv("PMC12202582-harvest-batches.csv", check.names = FALSE)
d$fraction <- round(d[["Affected parts"]] / d[["Total parts"]], 2)
batches <- c("I", "II", "III", "IV", "V")
seeds <- c(1111, 2222, 3333, 4444, 5555)

# 1. fraction = round(a + b * draw, 2) for 20 consecutive rnorm() or runif() draws, at every
#    offset 0-2980 of seeds 1111-5555 (least-squares a, b; a hit needs every residual <= 0.005)
best <- Inf
for (k in 1:5) {
  f <- d$fraction[d$Batch == batches[k]]
  for (kind in c("rnorm", "runif")) {
    set.seed(seeds[k])
    s <- if (kind == "rnorm") rnorm(3000) else runif(3000)
    for (off in 0:2980) {
      z <- s[(off + 1):(off + 20)]
      r <- max(abs(resid(lm(f ~ z))))
      best <- min(best, r)
    }
  }
}
cat(sprintf("1. rnorm/runif windows, seeds 1111-5555, offsets 0-2980: smallest max residual %.4f (a hit needs <= 0.005)\n", best))

# 2. fraction x 100 = sample(lo:hi, 20, replace = TRUE), fresh seed or after rnorm(20)
best2 <- 0
for (k in 1:5) {
  f <- round(100 * d$fraction[d$Batch == batches[k]])
  for (s in c(1:200, seeds)) for (pre in 0:1) for (lo in 1:12) for (hi in 13:30) {
    set.seed(s)
    if (pre == 1) rnorm(20)
    best2 <- max(best2, sum(sample(lo:hi, 20, replace = TRUE) == f))
  }
}
cat(sprintf("2. sample(lo:hi, 20, TRUE), seeds 1-200 and 1111-5555: at most %d of 20 values agree in any batch\n", best2))
