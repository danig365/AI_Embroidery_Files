import os
import requests
import base64
import time
import random

class OpenAIService:
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY not set in environment variables")
        self.model_name = os.getenv('OPENAI_IMAGE_MODEL', 'gpt-image-1.5')
        self.default_quality = os.getenv('OPENAI_IMAGE_QUALITY', 'medium')
        self.max_retries = 3
        self.base_delay = 2  # seconds
    
    def _retry_with_backoff(self, func, *args, **kwargs):
        """Execute a function with exponential backoff retry logic."""
        last_error = None
        for attempt in range(1, self.max_retries + 1):
            result = func(*args, **kwargs)
            if result['success']:
                return result
            
            last_error = result.get('error', 'Unknown error')
            
            # Don't retry on non-transient errors (e.g. content policy, invalid prompt)
            if any(x in str(last_error).lower() for x in ['content policy', 'invalid', 'billing', 'quota']):
                print(f"❌ Non-retryable error: {last_error}")
                return result
            
            if attempt < self.max_retries:
                delay = self.base_delay * (2 ** (attempt - 1)) + random.uniform(0, 1)
                print(f"⚠️ Attempt {attempt}/{self.max_retries} failed: {last_error}")
                print(f"🔄 Retrying in {delay:.1f}s...")
                time.sleep(delay)
            else:
                print(f"❌ All {self.max_retries} attempts failed. Last error: {last_error}")
        
        return {'success': False, 'error': f"Failed after {self.max_retries} attempts. Last error: {last_error}"}
    
    def _generate_image_once(self, prompt, size="1024x1024", quality=None):
        """
        Generate image using configured image model (single attempt, no retry).
        This model returns base64 by default.
        """
        try:
            quality = quality or self.default_quality
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model_name,
                "prompt": prompt,
                "n": 1,
                "size": size,
                "quality": quality
            }
            
            print(f"🎨 Generating image with model: {self.model_name}")
            print(f"📝 Prompt: {prompt[:100]}...")
            print(f"🎯 Quality: {quality}, Size: {size}")
            
            response = requests.post(
                "https://api.openai.com/v1/images/generations",
                headers=headers,
                json=data,
                timeout=180
            )
            
            response.raise_for_status()
            result = response.json()
            
            if 'data' not in result or len(result['data']) == 0:
                print(f"❌ No data in response")
                return {
                    'success': False,
                    'error': 'No image data returned from API'
                }
            
            image_data = result['data'][0]
            
            if 'b64_json' in image_data:
                print(f"✅ Image generated successfully (base64 format)")
                print(f"📊 Usage: {result.get('usage', {})}")
                return {
                    'success': True,
                    'image_url': None,
                    'b64_json': image_data['b64_json']
                }
            elif 'url' in image_data:
                print(f"✅ Image generated successfully (URL format)")
                return {
                    'success': True,
                    'image_url': image_data['url'],
                    'b64_json': None
                }
            else:
                print(f"❌ Unexpected response format: {list(image_data.keys())}")
                return {
                    'success': False,
                    'error': f'Unexpected API response format'
                }
            
        except requests.exceptions.Timeout:
            error_msg = "Image generation timeout (180s). Please try again."
            print(f"❌ Timeout Error: {error_msg}")
            return {'success': False, 'error': error_msg}
            
        except requests.exceptions.ConnectionError:
            error_msg = "Connection error reaching OpenAI API."
            print(f"❌ Connection Error: {error_msg}")
            return {'success': False, 'error': error_msg}
            
        except requests.exceptions.HTTPError as e:
            error_msg = str(e)
            status_code = e.response.status_code if e.response is not None else 0
            if e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg = error_detail.get('error', {}).get('message', str(e))
                except:
                    error_msg = e.response.text
            
            print(f"❌ OpenAI API Error ({status_code}): {error_msg}")
            return {
                'success': False,
                'error': f"OpenAI API Error: {error_msg}"
            }
            
        except Exception as e:
            print(f"❌ Image generation error: {str(e)}")
            import traceback
            traceback.print_exc()
            return {'success': False, 'error': f'Error: {str(e)}'}
    
    def generate_image(self, prompt, size="1024x1024", quality=None):
        """Generate image with automatic retry (up to 3 attempts with backoff)."""
        return self._retry_with_backoff(self._generate_image_once, prompt, size, quality)
    
    def generate_dual_images(self, prompt, style="", size="1024x1024", quality=None):
        """
        Generate TWO images: normal style and embroidery style preview.
        Each image has independent retry logic (up to 3 attempts each).
        """
        try:
            print(f"\n🎨 DUAL IMAGE GENERATION")
            print(f"📝 Base Prompt: {prompt}")
            print(f"🎯 Style: {style if style else 'Default'}")
            print(f"="*60)
            
            # Image 1: Normal style
            print(f"\n[1/2] Generating normal image...")
            normal_prompt = f"{prompt} {style}" if style else prompt
            normal_result = self.generate_image(normal_prompt, size, quality)
            
            if not normal_result['success']:
                return {
                    'success': False,
                    'error': f"Normal image generation failed: {normal_result['error']}"
                }
            
            # Image 2: Embroidery style preview
            print(f"\n[2/2] Generating embroidery preview...")
            embroidery_prompt = f"{prompt}, embroidery style, textile art, stitched design, thread work"
            embroidery_result = self.generate_image(embroidery_prompt, size, quality)
            
            if not embroidery_result['success']:
                return {
                    'success': False,
                    'error': f"Embroidery preview generation failed: {embroidery_result['error']}"
                }
            
            print(f"\n✅ Both images generated successfully!")
            print(f"="*60)
            
            return {
                'success': True,
                'normal_image': normal_result,
                'embroidery_preview': embroidery_result
            }
            
        except Exception as e:
            print(f"❌ Dual generation error: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': f'Dual generation error: {str(e)}'
            }
    
    def save_base64_image(self, b64_data, save_path):
        """
        Save base64 encoded image to file
        """
        try:
            print(f"💾 Saving base64 image to: {save_path}")
            
            # Decode base64 to bytes
            image_bytes = base64.b64decode(b64_data)
            
            # Write to file
            with open(save_path, 'wb') as f:
                f.write(image_bytes)
            
            file_size = len(image_bytes)
            print(f"✅ Image saved successfully: {save_path} ({file_size:,} bytes)")
            return True
            
        except Exception as e:
            print(f"❌ Error saving base64 image: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def download_image(self, url, save_path):
        """
        Download image from URL to local path
        """
        try:
            print(f"⬇️ Downloading image from: {url}")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                f.write(response.content)
            
            print(f"✅ Image downloaded to: {save_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error downloading image: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
