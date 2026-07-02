class SequentialInvoiceNumberGenerator:
    def format(self, sequence: int) -> str:
        return f"INV-{sequence:04d}"
