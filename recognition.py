import cv2
import imutils
from imutils.perspective import four_point_transform
import numpy as np
import os
import time

# 创建保存目录
base_dir = os.path.dirname(os.path.abspath(__file__))
photos_dir = os.path.join(base_dir, "photos")
os.makedirs(photos_dir, exist_ok=True)

# 计数器用于生成唯一文件名
image_counter = 0


def read_image(path):
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)


def write_image(path, image):
    ok, encoded = cv2.imencode(os.path.splitext(path)[1], image)
    if ok:
        encoded.tofile(path)
    return ok


def save_processing_steps(img, prefix, region):
    """保存图像处理过程中的各个步骤"""
    global image_counter
    timestamp = time.strftime("%Y%m%d%H%M%S")

    # 保存原始图像
    original_path = os.path.join(photos_dir, f"{prefix}_{region}_{image_counter}_original.jpg")
    write_image(original_path, img)

    # 灰度图
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray_path = os.path.join(photos_dir, f"{prefix}_{region}_{image_counter}_gray.jpg")
    write_image(gray_path, gray)

    # 高斯滤波
    blurred = cv2.GaussianBlur(gray, (7, 7), 0)
    blurred_path = os.path.join(photos_dir, f"{prefix}_{region}_{image_counter}_blurred.jpg")
    write_image(blurred_path, blurred)

    # 二值化
    thresh = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 2)
    thresh_path = os.path.join(photos_dir, f"{prefix}_{region}_{image_counter}_thresh.jpg")
    write_image(thresh_path, thresh)

    # 边缘检测
    edged = cv2.Canny(blurred, 10, 100)
    edged_path = os.path.join(photos_dir, f"{prefix}_{region}_{image_counter}_edged.jpg")
    write_image(edged_path, edged)

    image_counter += 1
    return gray, blurred, thresh, edged


def getFourPtTrans(img, prefix="image", region="main"):
    '''
    返回最大矩形框的极点坐标矩阵(4,2)
    并保存处理过程中的各个步骤
    '''
    # 保存处理步骤
    gray, blurred, thresh, edged = save_processing_steps(img, prefix, region)

    # 从边缘图中寻找轮廓
    cnts = cv2.findContours(edged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = cnts[1] if imutils.is_cv3() else cnts[0]
    docCnt = None

    if len(cnts) > 0:
        cnts = sorted(cnts, key=cv2.contourArea, reverse=True)
        for c in cnts:
            peri = cv2.arcLength(c, True)
            approx = cv2.approxPolyDP(c, 0.02 * peri, True)
            if len(approx) == 4:
                docCnt = approx
                break

    if docCnt is None:
        h, w = img.shape[:2]
        docCnt = np.array([[0, 0], [w, 0], [w, h], [0, h]], dtype=np.float32)
    else:
        docCnt = docCnt.reshape(4, 2)
    return docCnt


def getXY(docCnt):
    minX, minY = docCnt[0]
    maxX, maxY = docCnt[0]
    for i in range(1, 4):
        minX = min(minX, docCnt[i][0])
        maxX = max(maxX, docCnt[i][0])
        minY = min(minY, docCnt[i][1])
        maxY = max(maxY, docCnt[i][1])
    return tuple(map(int, (minX, minY, maxX, maxY)))


def judgeQ(x, y):
    if x < 6:
        return x + (y - 1) // 4 * 5
    else:
        return ((x - 1) // 5 - 1) * 25 + 10 + (x - 1) % 5 + 1 + (y - 1) // 4 * 5


def judgeAns(y):
    if y % 4 == 1:
        return 'A'
    if y % 4 == 2:
        return 'B'
    if y % 4 == 3:
        return 'C'
    if y % 4 == 0:
        return 'D'


def judge0(x, y):
    return (judgeQ(x, y), judgeAns(y))


xt1 = [0, 110, 210, 310, 410, 565, 713, 813, 913, 1013, 1163, 1305, 1405, 1505, 1605, 1750, 1895, 1995, 2095, 2195,
       2295]
yt1 = [0, 125, 175, 225, 300, 422, 471, 520, 600, 716, 766, 817, 902, 1012, 1064, 1113, 1195, 1309, 1357, 1409, 1479]


def markOnImg(img, width, height, region="mark", corners=None):
    '''在四点标记的图片上，将涂黑的选项标记，并返回(图片,坐标)'''
    # 保存处理步骤
    save_processing_steps(img, "mark", region)

    docCnt = corners if corners is not None else getFourPtTrans(img, "mark", region)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    paper = four_point_transform(img, docCnt)
    warped = four_point_transform(gray, docCnt)

    # 保存变换后的图像
    warped_path = os.path.join(photos_dir, f"warped_{region}_{image_counter}.jpg")
    write_image(warped_path, warped)

    # 灰度图二值化
    thresh = cv2.adaptiveThreshold(warped, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 15, 2)

    # 保存二值化图像
    thresh_path = os.path.join(photos_dir, f"thresh_{region}_{image_counter}.jpg")
    write_image(thresh_path, thresh)

    # resize
    thresh = cv2.resize(thresh, (width, height), cv2.INTER_LANCZOS4)
    paper = cv2.resize(paper, (width, height), cv2.INTER_LANCZOS4)
    warped = cv2.resize(warped, (width, height), cv2.INTER_LANCZOS4)

    ChQImg = cv2.blur(thresh, (13, 13))
    # 二值化
    ChQImg = cv2.threshold(ChQImg, 120, 225, cv2.THRESH_BINARY)[1]

    # 保存模糊后的二值化图像
    blurred_thresh_path = os.path.join(photos_dir, f"blurred_thresh_{region}_{image_counter}.jpg")
    write_image(blurred_thresh_path, ChQImg)

    Answer = []

    # 二值图中找答案轮廓
    cnts = cv2.findContours(ChQImg, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    cnts = cnts[1] if imutils.is_cv3() else cnts[0]
    for c in cnts:
        x, y, w, h = cv2.boundingRect(c)
        if w > 50 and h > 20 and w < 100 and h < 100:
            M = cv2.moments(c)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                if corners is not None and (not is_filled(warped, cX, cY) or
                                            (region == "answer" and cX < 565 and cY > 600)):
                    continue
                cv2.drawContours(paper, c, -1, (0, 0, 255), 5)
                cv2.circle(paper, (cX, cY), 7, (255, 255, 255), 2)
                Answer.append((cX, cY))

    # 保存标记后的图像
    marked_path = os.path.join(photos_dir, f"marked_{region}_{image_counter}.jpg")
    write_image(marked_path, paper)

    return paper, Answer


def is_filled(gray, x, y):
    """A pencil mark is consistently darker than the surrounding printed form."""
    patch = gray[max(0, y-8):y+8, max(0, x-14):x+14]
    local = gray[max(0, y-28):y+28, max(0, x-35):x+35]
    if not patch.size or not local.size:
        return False
    threshold = np.percentile(local, 80) - 35
    return np.mean(patch < threshold) >= .75


def find_template_regions(image):
    """Locate the three red grid borders of the documented answer sheet template."""
    height, width = image.shape[:2]
    blue, green, red = image.astype(np.int16).transpose(2, 0, 1)
    mask = ((red-green > 9) & (red-blue > 4)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    regions = {}
    for contour in sorted(contours, key=cv2.contourArea, reverse=True):
        x, y, w, h = cv2.boundingRect(contour)
        if w > .50*width and h > .35*height and y > .20*height:
            kind = 'answer'
        elif .22*width < w < .50*width and .15*height < h < .35*height and y < .30*height and x > .25*width:
            kind = 'number'
        elif .06*width < w < .20*width and .15*height < h < .35*height and y < .30*height and x > .55*width:
            kind = 'subject'
        else:
            continue
        if kind in regions:
            continue
        hull = cv2.convexHull(contour)
        quad = cv2.approxPolyDP(hull, .02*cv2.arcLength(hull, True), True).reshape(-1, 2)
        if len(quad) != 4 or kind == 'number':
            quad = cv2.boxPoints(cv2.minAreaRect(contour))
        regions[kind] = quad
    return regions if len(regions) == 3 else None


def read_template_number(image, corners):
    """The printed number grid has ten columns and ten digit rows."""
    raw = cv2.resize(four_point_transform(image, corners), (1000, 1000))
    gray = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
    digits = []
    for col in range(10):
        x = 45 + col*100
        chosen = [str(digit) for digit in range(10) if is_filled(gray, x, 268+68*digit)]
        digits.append(chosen[0] if len(chosen) == 1 else '?')
    return ''.join(digits) if any(digit != '?' for digit in digits) else 'Nan'


def solve(imgPath):
    filename = os.path.splitext(os.path.basename(imgPath))[0]

    image = read_image(imgPath)
    if image is None:
        print(f"错误：无法读取图片 {imgPath}")
        return None, None

    # 保存原始图像
    original_path = os.path.join(photos_dir, f"{filename}_original.jpg")
    write_image(original_path, image)

    regions = find_template_regions(image)
    if regions is None:
        ansCnt = getFourPtTrans(image, "main", "main")
        xy = getXY(ansCnt)
        stuNum = image[:xy[1], xy[0]:xy[2]]
        if stuNum.size == 0:
            raise ValueError("未找到学号区域，请确保答题卡完整入镜。")
        numCnt = getFourPtTrans(stuNum, "number", "number")
        xy = getXY(numCnt)
        course = image[:int(xy[3] * 1.1), xy[2]:]
        if course.size == 0:
            raise ValueError("未找到科目区域，请确保答题卡版式与示例一致。")
        write_image(os.path.join(photos_dir, f"{filename}_stu_num.jpg"), stuNum)
        write_image(os.path.join(photos_dir, f"{filename}_course.jpg"), course)
    else:
        stuNum = course = image
        write_image(os.path.join(photos_dir, f"{filename}_stu_num.jpg"), four_point_transform(image, regions['number']))
        write_image(os.path.join(photos_dir, f"{filename}_course.jpg"), four_point_transform(image, regions['subject']))

    '''处理答案'''
    width1, height1 = 2300, 1500
    ansImg, Answer = markOnImg(image, width1, height1, "answer", regions["answer"] if regions else None)

    IDAnswer = []
    for a in Answer:
        for x in range(0, len(xt1) - 1):
            if a[0] > xt1[x] and a[0] < xt1[x + 1]:
                for y in range(0, len(yt1) - 1):
                    if a[1] > yt1[y] and a[1] < yt1[y + 1]:
                        IDAnswer.append(judge0(x + 1, y + 1))

    IDAnswer.sort()
    options = cv2.resize(ansImg, (600, 400))

    # 保存选项图片
    options_path = os.path.join(photos_dir, f"{filename}_options.jpg")
    write_image(options_path, options)

    '''处理学号'''
    width2, height2 = 1000, 1000
    numImg, Answer = markOnImg(stuNum, width2, height2, "number", regions["number"] if regions else None)

    Answer.sort()
    yt2 = [227, 311, 374, 442, 509, 577, 644, 711, 781, 844]

    NO = ''
    for a in Answer:
        for y in range(len(yt2) - 1):
            if a[1] > yt2[y] and a[1] < yt2[y + 1]:
                NO += str(y)
    if regions:
        NO = read_template_number(image, regions["number"])
    elif NO == '':
        NO = "Nan"
    number = cv2.resize(numImg, (300, 200))

    # 保存学号图片
    number_path = os.path.join(photos_dir, f"{filename}_number.jpg")
    write_image(number_path, number)

    '''处理科目'''
    width3, height3 = 300, 1000
    courseImg, Answer = markOnImg(course, width3, height3, "subject", regions["subject"] if regions else None)
    yt3 = list(range(250, 1000, 65))
    course_list = ['政治', '语文', '数学', '物理', '化学', '英语',
                   '历史', '地理', '生物', '文综', '理综']

    s = -1
    for _, cy in Answer:
        for y in range(len(yt3) - 1):
            if yt3[y] < cy < yt3[y + 1]:
                s = y

    subject = cv2.resize(courseImg, (150, 400))
    course_checked = "Nan"
    if s != -1:
        course_checked = course_list[s]

    # 保存科目图片
    subject_path = os.path.join(photos_dir, f"{filename}_subject.jpg")
    write_image(subject_path, subject)

    print(f"处理完成！所有图像处理步骤已保存到: {photos_dir}")

    return ((number, subject, options), (NO, course_checked, IDAnswer))


if __name__ == "__main__":
    img_path = "img2.jpg"
    (number, subject, options), (NO, course, IDAnswer) = solve(img_path)

    cv2.imshow("options", options)
    cv2.imshow('number', number)
    cv2.imshow('subject', subject)
    print("学号:", NO)
    print("科目:", course)
    print("答案:", IDAnswer)
    cv2.waitKey()
    cv2.destroyAllWindows()