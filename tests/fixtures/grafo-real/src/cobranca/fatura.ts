export class Fatura {
  total(): number { return calcularJuros(10) }
}
export function calcularJuros(v: number): number { return v * 1.1 }
