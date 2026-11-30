import { Fatura } from "./fatura"
export function emitir(): number { return new Fatura().total() }
