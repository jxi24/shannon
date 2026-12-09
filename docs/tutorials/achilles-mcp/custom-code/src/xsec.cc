// Your own theory code: the e+e- -> mu+mu- total cross section at Born level, by
// integrating dsigma/dcos(theta) = (pi alpha^2 / 2s)(1 + cos^2 theta) with Simpson's rule.
// Every physics input arrives on the command line from the spec's parameters; nothing
// is typed here. Writes JSON to the path given last.
#include <cmath>
#include <cstdio>
#include <cstdlib>

int main(int argc, char** argv) {
    if (argc != 6) { std::fprintf(stderr, "usage: xsec SQRT_S ALPHA GEV2_TO_PB N OUT\n"); return 2; }
    const double sqrt_s = std::atof(argv[1]), alpha = std::atof(argv[2]);
    const double gev2_to_pb = std::atof(argv[3]);
    const int n = std::atoi(argv[4]);                 // Simpson intervals, even
    if (n < 2 || n % 2) { std::fprintf(stderr, "N must be even and >= 2\n"); return 2; }
    const double s = sqrt_s * sqrt_s;
    auto dsig = [&](double c) { return M_PI * alpha * alpha / (2 * s) * (1 + c * c); };
    const double h = 2.0 / n;
    double sum = dsig(-1) + dsig(1);
    for (int i = 1; i < n; ++i) sum += (i % 2 ? 4 : 2) * dsig(-1 + i * h);
    const double sigma_pb = sum * h / 3 * gev2_to_pb;
    FILE* out = std::fopen(argv[5], "w");
    if (!out) { std::perror(argv[5]); return 1; }
    std::fprintf(out, "{\"sqrt_s\": %.17g, \"sigma_pb\": %.17g, \"intervals\": %d}\n",
                 sqrt_s, sigma_pb, n);
    return std::fclose(out) ? 1 : 0;
}
