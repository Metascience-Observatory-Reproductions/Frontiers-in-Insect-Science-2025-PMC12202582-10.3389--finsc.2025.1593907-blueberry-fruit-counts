# Regenerate the 100 'Total parts' cells of Supplementary Table 1, Sheet 2 (PMC12202582)
# with R itself, and compare them with the transcription.
# Run:  Rscript replay.R
d <- read.csv("PMC12202582-harvest-batches.csv", check.names = FALSE)
batches <- c("I", "II", "III", "IV", "V")
seeds <- c(1111, 2222, 3333, 4444, 5555)
ok <- 0
n <- 0
for (k in 1:5) {
  set.seed(seeds[k])
  generated <- round(rnorm(20, mean = 159, sd = 51.25))
  published <- d[d$Batch == batches[k], "Total parts"]
  m <- sum(generated == published)
  cat(sprintf("Batch %3s (set.seed(%d)): %d of %d cells reproduced\n", batches[k], seeds[k], m, length(published)))
  ok <- ok + m
  n <- n + length(published)
}
cat(sprintf("\n%d of %d 'Total parts' cells of SM Table 1, Sheet 2 reproduced in R.\n", ok, n))
quit(status = if (ok == n) 0 else 1)
