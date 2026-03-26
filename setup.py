from setuptools import setup, find_packages

setup(
    name='api-test-tool',
    version='1.0.0',
    description='A powerful API testing tool',
    long_description=open('README.md', 'r', encoding='utf-8').read(),
    long_description_content_type='text/markdown',
    author='Your Name',
    author_email='your.email@example.com',
    url='https://github.com/yourusername/api-test-tool',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        'requests>=2.28.0',
        'jinja2>=3.0.0'
    ],
    entry_points={
        'console_scripts': [
            'api-test=api_test_tool.cli.cli:CLI.run'
        ]
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.7',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
    ],
    python_requires='>=3.7',
)
