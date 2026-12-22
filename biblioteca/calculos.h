#ifndef CALCULOS_H
#define CALCULOS_H
#include <stdio.h>

/* Valores em centavos, positivos para receitas e negativos para despesas. */
void acumular(long long valor, int realizado, long long *saldo, long long *previsto);
long long faltam(long long meta, long long previsto);
#endif
