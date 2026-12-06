# Skill: Extração de Diários Oficiais e Anexos em PDF

## Quando aplicar
Diários oficiais municipais, anexos do SEI, resoluções digitalizadas e pautas regulatórias publicadas exclusivamente em `.pdf`.

## Fluxo de extração
1. Validar cabeçalho mágico `%PDF-` e registrar `Content-Length` e hash SHA-256 do binário.
2. Extrair texto com `pdfplumber` respeitando bounding boxes quando o diário possuir 2 ou 3 colunas.
3. Remover cabeçalhos e rodapés repetitivos (ex.: número de página, código verificador ICP-Brasil) apenas se não forem exigidos para auditoria.
4. Deshifenizar quebras de linha (`regula-\nmento` -> `regulamento`) preservando parágrafos e incisos (`Art. 1º`, `§ 2º`, `I -`).
5. **Detecção de OCR**: se a mediana de caracteres úteis por página for menor que 80, marcar `needs_ocr=true` e encaminhar o arquivo para a fila assíncrona de OCR.

## Checagens pós-extração
- Normalizar Unicode para forma `NFC`.
- Rejeitar saídas com mais de 0,5% de caracteres de substituição (`U+FFFD`).
- Preservar link original do PDF para conferência jurídica humana.
