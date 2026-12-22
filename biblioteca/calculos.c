#include "calculos.h"

void acumular(long long valor, int realizado, long long *saldo, long long *previsto) {
    *previsto += valor;
    if (realizado == 1) {
        *saldo += valor;
    }
}

long long faltam(long long meta, long long previsto) {
    if (previsto < meta && meta > 0) {
        return meta - previsto;
    }
    return 0;
}
