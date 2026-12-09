// SPDX-License-Identifier: GPL-3.0-or-later
// Pythia 8 -> HepMC3 driver for the Shannon pythia generator plugin.
//
//   pythia-hepmc-run <settings.cmnd> <seed> <nevents> <out.hepmc>
//
// All physics settings come from the .cmnd file (rendered by Shannon from the spec);
// this program fixes only the seed and event count and writes HepMC3 ASCII, with the
// generated cross section set on every event (GenCrossSection), for any analysis plugin.
// A key Pythia does not know makes readFile fail: nothing is silently ignored.
#include "Pythia8/Pythia.h"
#include "Pythia8Plugins/HepMC3.h"
#include <cstdlib>
#include <iostream>
#include <string>

int main(int argc, char* argv[]) {
  if (argc != 5) {
    std::cerr << "usage: " << argv[0] << " <settings.cmnd> <seed> <nevents> <out.hepmc>\n";
    return 2;
  }
  Pythia8::Pythia pythia;
  if (!pythia.readFile(argv[1])) return 3;
  pythia.readString("Random:setSeed = on");
  pythia.readString("Random:seed = " + std::to_string(std::atol(argv[2]) % 900000000));
  pythia.readString("Next:numberCount = 0");
  if (!pythia.init()) return 4;
  Pythia8::Pythia8ToHepMC tohepmc(argv[4]);
  const long nev = std::atol(argv[3]);
  long accepted = 0;
  for (long i = 0; i < nev; ++i) {
    if (!pythia.next()) continue;
    tohepmc.writeNextEvent(pythia);
    ++accepted;
  }
  pythia.stat();
  std::cout << "SHANNON sigma_mb " << pythia.info.sigmaGen() << " " << pythia.info.sigmaErr()
            << " accepted " << accepted << std::endl;
  return 0;
}
