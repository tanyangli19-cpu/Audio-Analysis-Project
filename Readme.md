The specific content and rationale are detailed in the main report; here, I will explain the source and usage flow of each file.

Attempt 01 
is unique. Initially, I planned to convert the M4A files recorded on an Apple phone directly to CSV, but I received multiple files starting with zeroes. I assumed this was a transcription error, but in reality, only the initial segment contained zero values.

audio_origin stores the raw audio data.

Stage S1: M4A to WAV to CSV
This stage shows the attempt to use WAV as a bridge for format conversion and operating via the command line. During the first conversion, the sample rate was forcibly altered. After identifying this issue, the format conversion was rerun, but the sample rate of all files remained the same, which is likely due to limitations of the audio acquisition device.

Stage S2: Data ProcessingThis code section processes the data from Stage S1, generates the synthesized audio, and stores the extracted features of the processed data in a JSON file.

Stage S3: VisualizationThis code section accesses the final JSON document generated in Stage S2 and maps the loudness (RMS) and low-frequency features (Bass Power) to a ripple visualization scheme.

具体内容和原理详见主报告；此处，我将解释每个文件的来源和使用流程。

尝试 01

比较特殊。最初，我计划将苹果手机录制的 M4A 文件直接转换为 CSV 格式，但收到的文件开头都是零。我以为是转录错误，但实际上只有初始片段包含零值。

audio_origin 存储原始音频数据。

阶段 S1：M4A 转 WAV 再转 CSV

此阶段尝试使用 WAV 作为格式转换的桥梁，并通过命令行进行操作。在第一次转换过程中，采样率被强制更改。发现此问题后，重新运行了格式转换，但所有文件的采样率保持不变，这可能是由于音频采集设备的限制。

阶段 S2：数据处理 此代码段处理来自阶段 S1 的数据，生成合成音频，并将处理后数据提取的特征存储在 JSON 文件中。

阶段 S3：可视化 此代码段访问阶段 S2 中生成的最终 JSON 文档，并将响度（RMS）和低频特征（低音功率）映射到涟漪可视化方案。

----------------------------------------------------------------------------

Usage Instructions: To run the complete code, please follow the S1, S2, S3 sequence. The core content can be accessed by starting from S2 and S3, directly utilizing the CSV format files.

Important Note: To view the corresponding visualization for different audio files in text S3, a number in the code must be modified.


使用说明：要运行完整代码，请按 S1、S2、S3 的顺序执行。核心内容可从 S2 和 S3 开始访问，直接使用 CSV 格式文件。

重要提示：要查看文本 S3 中不同音频文件的对应可视化效果，必须修改代码中的一个数字。

----------------------------------------------------------------------------

pip install -r requirement