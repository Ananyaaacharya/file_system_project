"""
Performance optimizations for FileSystem
"""

def optimize_list_files(self):
    """Optimized file listing with caching."""
    if not hasattr(self, '_file_cache'):
        self._file_cache = {}
        self._cache_valid = True
    
    if self._cache_valid:
        return self._file_cache.get('files', [])
    
    files = []
    for filename in self.directory.list_files():
        try:
            info = self.get_file_info(filename)
            files.append(info)
        except Exception as e:
            self.logger.warning(f"Error getting info for {filename}: {str(e)}")
    
    self._file_cache['files'] = files
    self._cache_valid = True
    return files


def invalidate_cache(self):
    """Invalidate file cache after modifications."""
    if hasattr(self, '_cache_valid'):
        self._cache_valid = False
