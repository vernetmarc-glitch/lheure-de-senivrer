#include "fargo3d.h"

/* Chantier S1 (labo/soleil) — disque C : gaz + deux familles de grains, d'après le setup
   fargo_multifluid de FARGO3D (Benítez-Llambay et al. 2019). Σ ∝ R^-1, H/R = 0,05 (R/R0)^0,25 ;
   poussière : EPSILON × Σ_gaz pour chaque famille jusqu'à RDUST (120 UA), coupée au-delà
   (bord du disque de poussière de HL Tauri) ; un plancher de 1e-6 évite les densités nulles. */

void _CondInit(int dust) {

  int i,j,k;
  real r, omega, coupe;

  real *rho  = Density->field_cpu;
  real *cs   = Energy->field_cpu;
  real *vphi = Vx->field_cpu;
  real *vr   = Vy->field_cpu;

  real rhog;

  i = j = k = 0;

  for (k=0; k<Nz+2*NGHZ; k++) {
    for (j=0; j<Ny+2*NGHY; j++) {
      for (i=0; i<Nx+2*NGHX; i++) {

	r     = Ymed(j);
	omega = sqrt(G*MSTAR/r/r/r);
	rhog  = SIGMA0*pow(r/R0,-SIGMASLOPE);

	if (!dust) {
	  rho[l]   = rhog;
	  vphi[l]  = omega*r*sqrt(1.0 + pow(ASPECTRATIO,2)*pow(r/R0,2*FLARINGINDEX)*
				  (2.0*FLARINGINDEX - 1.0 - SIGMASLOPE));
	  vr[l]    = 0.0;
	  cs[l]    = ASPECTRATIO*pow(r/R0,FLARINGINDEX)*omega*r;
	} else {
	  coupe   = (r <= RDUST ? 1.0 : exp(-pow((r-RDUST)/(0.05*RDUST),2)));
	  if (coupe < 1e-6) coupe = 1e-6;
	  rho[l]  = rhog*EPSILON*coupe;
	  vphi[l] = omega*r;
	  vr[l]   = 0.0;
	  cs[l]   = 0.0;
	}

	vphi[l] -= OMEGAFRAME*r;
      }
    }
  }
}

void CondInit() {

  int feedback = YES;

  Fluids[0] = CreateFluid("gas",GAS);
  SelectFluid(0);
  _CondInit(0);

  Fluids[1] = CreateFluid("dust1",DUST);
  SelectFluid(1);
  _CondInit(1);

  Fluids[2] = CreateFluid("dust2",DUST);
  SelectFluid(2);
  _CondInit(1);

  ColRate(INVSTOKES1, 0, 1, feedback);
  ColRate(INVSTOKES2, 0, 2, feedback);
}
