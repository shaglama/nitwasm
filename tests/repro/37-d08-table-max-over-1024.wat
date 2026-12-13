;; D8 (MEDIUM, valid refused; widens finding 24): a table maximum over 1024.
(module (table 0 10000 funcref) (func (export "f") (result i32) i32.const 1))
