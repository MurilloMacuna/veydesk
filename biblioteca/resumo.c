#include "calculos.h"

int main(void) {
    long long valor, meta, saldo = 0, previsto = 0;
    int realizado;
    if (scanf("%lld", &meta) != 1) {
        return 1;
    }
    while (scanf("%lld %d", &valor, &realizado) == 2) {
        acumular(valor, realizado, &saldo, &previsto);
    }
    printf("%lld %lld %lld\n", saldo, previsto, faltam(meta, previsto));
    return 0;
}
