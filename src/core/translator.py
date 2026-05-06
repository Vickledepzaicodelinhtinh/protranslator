"""
Translation Engine - giao tiếp với Claude API.
Xử lý prompt engineering chuyên biệt để giữ nguyên format và đảm bảo
chất lượng dịch thuật văn phong doanh nghiệp.
"""
import re
from typing import Optional, Callable
from anthropic import Anthropic, APIError

from .config import LANGUAGE_FULL_NAMES, TONE_INSTRUCTIONS


class TranslationEngine:
    """Engine dịch dùng Claude API với prompt được tối ưu cho doanh nghiệp."""

    def __init__(self, api_key: str, model: str = 'claude-sonnet-4-6'):
        if not api_key or not api_key.strip():
            raise ValueError("API key không được để trống.")
        self.client = Anthropic(api_key=api_key.strip())
        self.model = model

    def _build_system_prompt(
        self,
        source_lang: str,
        target_lang: str,
        tone: str = 'business',
        preserve_terms: Optional[list] = None,
    ) -> str:
        """Xây dựng system prompt cho LLM."""
        src_name = LANGUAGE_FULL_NAMES.get(source_lang, source_lang)
        tgt_name = LANGUAGE_FULL_NAMES.get(target_lang, target_lang)
        tone_instruction = TONE_INSTRUCTIONS.get(tone, TONE_INSTRUCTIONS['business'])

        prompt = f"""You are a professional translator specializing in {src_name} to {tgt_name} translation.

# Translation Requirements

## Tone & Style
{tone_instruction}

## CRITICAL Format Preservation Rules
1. **Preserve ALL whitespace exactly**: line breaks, tabs, indentation, spacing between words.
2. **Preserve ALL formatting markers**: markdown (**, *, #, -, >, `), HTML tags, XML tags, LaTeX commands.
3. **Preserve ALL placeholders unchanged**: {{variable}}, %s, %d, $var, #VAR#, etc.
4. **Preserve ALL technical elements**: URLs, email addresses, file paths, code snippets, numbers, dates.
5. **Preserve list structure**: numbered lists (1., 2.), bullet points (-, *), keep same order.
6. **Preserve table structure**: keep | separators and row alignment intact.
7. **Empty lines stay empty** - do not collapse or add extra blank lines.

## Translation Quality
- Translate naturally and fluently in {tgt_name}, NOT word-by-word.
- Use idiomatic expressions appropriate for the target language.
- For Vietnamese output: use proper diacritics, natural Vietnamese sentence structure.
- For business documents: use industry-standard terminology.
- Names of people, brands, and proper nouns: keep original unless there's an established translation.

## Output Rules
- Output ONLY the translated text. No explanations, no notes, no metadata.
- Do NOT wrap output in quotes or code blocks unless the original was wrapped.
- Do NOT add prefixes like "Translation:" or "Here is the translation:".
- If the input is already in {tgt_name}, return it unchanged.
"""

        if preserve_terms:
            terms_list = '\n'.join(f'  - "{t}"' for t in preserve_terms if t.strip())
            if terms_list:
                prompt += f"\n## Terms to Keep Unchanged\n{terms_list}\n"

        return prompt

    def translate_text(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
        tone: str = 'business',
        preserve_terms: Optional[list] = None,
    ) -> str:
        """Dịch một đoạn text (không quá dài). Giữ nguyên format."""
        if not text or not text.strip():
            return text

        # Nếu cùng ngôn ngữ thì trả về luôn
        if source_lang == target_lang:
            return text

        system_prompt = self._build_system_prompt(
            source_lang, target_lang, tone, preserve_terms
        )

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=8000,
                system=system_prompt,
                messages=[{'role': 'user', 'content': text}],
            )
            translated = response.content[0].text
            return self._clean_output(translated, text)
        except APIError as e:
            raise RuntimeError(f"Lỗi API Claude: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"Lỗi dịch: {str(e)}")

    def _clean_output(self, output: str, original: str) -> str:
        """Dọn dẹp output - loại bỏ các pattern thừa thường gặp."""
        # Loại bỏ các prefix thừa nếu có (phòng trường hợp model không tuân thủ)
        prefixes_to_strip = [
            'Translation:', 'Here is the translation:', 'Translated text:',
            'Bản dịch:', '翻訳:', '번역:', 'Traduction:', 'Übersetzung:',
            'Traducción:', '翻译:',
        ]
        cleaned = output
        for prefix in prefixes_to_strip:
            if cleaned.lstrip().lower().startswith(prefix.lower()):
                idx = cleaned.lower().find(prefix.lower())
                cleaned = cleaned[idx + len(prefix):].lstrip(' :\n')
                break

        # Bảo toàn whitespace đầu/cuối giống bản gốc
        leading_ws = re.match(r'^\s*', original).group()
        trailing_ws = re.search(r'\s*$', original).group()
        cleaned = cleaned.strip()
        return f"{leading_ws}{cleaned}{trailing_ws}"

    def translate_long_text(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
        tone: str = 'business',
        preserve_terms: Optional[list] = None,
        max_chunk_size: int = 3000,
        progress_callback: Optional[Callable[[int, int], None]] = None,
    ) -> str:
        """
        Dịch văn bản dài bằng cách chia thành chunks theo paragraph.
        progress_callback(current, total) được gọi sau mỗi chunk.
        """
        if not text or not text.strip():
            return text

        chunks = self._split_into_chunks(text, max_chunk_size)
        total = len(chunks)
        translated_chunks = []

        for i, chunk in enumerate(chunks):
            translated = self.translate_text(
                chunk, source_lang, target_lang, tone, preserve_terms
            )
            translated_chunks.append(translated)
            if progress_callback:
                progress_callback(i + 1, total)

        return ''.join(translated_chunks)

    def _split_into_chunks(self, text: str, max_size: int) -> list:
        """
        Chia text thành chunks, ưu tiên break tại double newline (paragraph),
        sau đó tới single newline, cuối cùng mới tới câu.
        Giữ nguyên separator để khi join lại không bị mất format.
        """
        if len(text) <= max_size:
            return [text]

        # Chia theo paragraph (double newline) trước - giữ separator
        paragraphs = re.split(r'(\n\s*\n)', text)
        chunks = []
        current = ''

        for part in paragraphs:
            if len(current) + len(part) <= max_size:
                current += part
            else:
                if current:
                    chunks.append(current)
                # Nếu bản thân part đã quá lớn, chia nhỏ thêm bằng newline
                if len(part) > max_size:
                    sub_chunks = self._split_by_lines(part, max_size)
                    chunks.extend(sub_chunks[:-1])
                    current = sub_chunks[-1] if sub_chunks else ''
                else:
                    current = part

        if current:
            chunks.append(current)
        return chunks

    def _split_by_lines(self, text: str, max_size: int) -> list:
        """Chia tiếp text quá lớn bằng newline rồi tới câu."""
        lines = re.split(r'(\n)', text)
        chunks = []
        current = ''
        for line in lines:
            if len(current) + len(line) <= max_size:
                current += line
            else:
                if current:
                    chunks.append(current)
                if len(line) > max_size:
                    # Chia theo câu nếu line vẫn quá dài
                    sentences = re.split(r'([.!?]\s+)', line)
                    for s in sentences:
                        if len(current) + len(s) <= max_size:
                            current += s
                        else:
                            if current:
                                chunks.append(current)
                            current = s
                else:
                    current = line
        if current:
            chunks.append(current)
        return chunks

    def test_connection(self) -> tuple:
        """Test API key có hợp lệ không. Trả về (success, message)."""
        try:
            self.client.messages.create(
                model=self.model,
                max_tokens=10,
                messages=[{'role': 'user', 'content': 'Hi'}],
            )
            return True, "Kết nối API thành công."
        except APIError as e:
            return False, f"API Error: {str(e)}"
        except Exception as e:
            return False, f"Lỗi: {str(e)}"
